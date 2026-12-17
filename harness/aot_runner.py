#!/usr/bin/env python3
"""
Pillar 4: AOT & Algorithmic Compute Kernel Shootout (8 pure-.m kernels).
Measures compile time, binary size, cold process time, and warm in-process kernel time
across NumKit (VM+Tiered JIT), NumKit AOT (`numkit build`), RunMat CPU (VM+Cranelift JIT),
RunMat AOT (`runmat compile`), and MATLAB R2025b JIT.
"""

from __future__ import annotations

import re
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from .engines import (
    SHOOTOUT_ROOT,
    EngineInventory,
    copy_m_clean,
    run_engine_script,
    runmat_env,
    write_m_clean,
    write_runmat_toml,
)

AOT_KERNELS_DIR = SHOOTOUT_ROOT / "suites" / "aot_kernels"


def _make_x_wrapper(kernel_path: Path, fn_name: str, reps: int = 20) -> str:
    """Create a nullary function executing the kernel body `reps` times inside one
    AOT binary to separate pure native compute latency from Windows CreateProcess overhead."""
    src = kernel_path.read_text(encoding="utf-8-sig", errors="replace")
    lines = src.splitlines()
    body_lines: list[str] = []
    in_body = False
    for ln in lines:
        if not in_body:
            if re.match(r"^\s*function\b", ln):
                in_body = True
            continue
        body_lines.append(ln)
    while body_lines and not body_lines[-1].strip():
        body_lines.pop()
    if body_lines and body_lines[-1].strip() == "end":
        body_lines.pop()

    indented = "\n".join(("        " + ln) if ln.strip() else "" for ln in body_lines)
    return (
        f"function total = {fn_name}_x{reps}()\n"
        f"    total = 0.0;\n"
        f"    for nk_rep = 1:{reps}\n"
        f"{indented}\n"
        f"        total = total + chk;\n"
        f"    end\n"
        f"end\n"
    )


def _measure_numkit_aot(inv: EngineInventory, kernel_path: Path) -> dict[str, Any]:
    assert inv.numkit_exe is not None
    fn_name = kernel_path.stem
    with tempfile.TemporaryDirectory(prefix="nk_so_aot_") as td:
        td_path = Path(td)
        src_copy = td_path / kernel_path.name
        copy_m_clean(kernel_path, src_copy)
        exe_ext = ".exe" if sys.platform == "win32" else ""
        exe1 = td_path / f"{fn_name}{exe_ext}"

        t0 = time.perf_counter()
        p1 = subprocess.run(
            [str(inv.numkit_exe), "build", str(src_copy), "-o", str(exe1)],
            cwd=str(td_path),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        compile_ms = (time.perf_counter() - t0) * 1000.0
        if p1.returncode != 0 or not exe1.is_file():
            err = ((p1.stderr or p1.stdout).strip().splitlines() or ["build failed"])[-1]
            return {"status": "unsupported", "compile_ms": round(compile_ms, 1), "error": err[:300]}

        size_kb = round(exe1.stat().st_size / 1024.0, 1)

        # Warmup + 5 process timings for 1x binary
        chk = None
        w = subprocess.run([str(exe1)], capture_output=True, text=True, timeout=30)
        for ln in reversed((w.stdout or "").splitlines()):
            try:
                chk = float(ln.strip())
                break
            except ValueError:
                pass

        times_1x: list[float] = []
        for _ in range(5):
            st = time.perf_counter()
            r = subprocess.run([str(exe1)], capture_output=True, text=True, timeout=30)
            dt = (time.perf_counter() - st) * 1000.0
            if r.returncode != 0:
                return {"status": "runtime_error", "compile_ms": round(compile_ms, 1), "binary_kb": size_kb}
            times_1x.append(dt)

        # Build multi-rep wrapper to subtract Windows process-spawn overhead
        reps = 100 if min(times_1x) < 25.0 else 20
        xk_path = td_path / f"{fn_name}_x{reps}.m"
        write_m_clean(xk_path, _make_x_wrapper(kernel_path, fn_name, reps))
        exek = td_path / f"{fn_name}_x{reps}{exe_ext}"
        pk = subprocess.run(
            [str(inv.numkit_exe), "build", str(xk_path), "-o", str(exek)],
            cwd=str(td_path),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        pure_ms = None
        if pk.returncode == 0 and exek.is_file():
            subprocess.run([str(exek)], capture_output=True, text=True, timeout=60)
            times_kx: list[float] = []
            for _ in range(5):
                st = time.perf_counter()
                rk = subprocess.run([str(exek)], capture_output=True, text=True, timeout=60)
                dtk = (time.perf_counter() - st) * 1000.0
                if rk.returncode == 0:
                    times_kx.append(dtk)
            if times_kx:
                delta_min = max(0.001, min(times_kx) - min(times_1x))
                pure_ms = round(delta_min / float(reps - 1), 4)

        return {
            "status": "ok",
            "compile_ms": round(compile_ms, 1),
            "binary_kb": size_kb,
            "exe_wall_median_ms": round(statistics.median(times_1x), 3),
            "exe_wall_min_ms": round(min(times_1x), 3),
            "pure_compute_ms": pure_ms if pure_ms is not None else round(min(times_1x), 3),
            "checksum": chk,
        }


def _probe_runmat_aot(inv: EngineInventory, kernel_path: Path) -> dict[str, Any]:
    assert inv.runmat_exe is not None
    fn_name = kernel_path.stem
    with tempfile.TemporaryDirectory(prefix="rm_so_aot_") as td:
        td_path = Path(td)
        src_copy = td_path / kernel_path.name
        copy_m_clean(kernel_path, src_copy)
        write_runmat_toml(td_path, compat="matlab", gpu=False, source_roots=["."])
        exe_ext = ".exe" if sys.platform == "win32" else ""
        exe_out = td_path / f"{fn_name}_rm{exe_ext}"
        env = runmat_env(inv)
        t0 = time.perf_counter()
        try:
            p = subprocess.run(
                [str(inv.runmat_exe), "--config", str(td_path / "runmat.toml"), "compile", str(src_copy), "-o", str(exe_out)],
                cwd=str(td_path),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=90,
            )
            compile_ms = (time.perf_counter() - t0) * 1000.0
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "compile_ms": 90000.0, "error": "timeout (90s)"}

        if p.returncode != 0 or not exe_out.is_file():
            lines = [ln.strip() for ln in ((p.stderr or "") + "\n" + (p.stdout or "")).splitlines() if ln.strip()]
            err = " | ".join(lines[-3:])[:350]
            return {"status": "compile_error", "compile_ms": round(compile_ms, 1), "error": err}

        size_kb = round(exe_out.stat().st_size / 1024.0, 1)
        subprocess.run([str(exe_out)], capture_output=True, text=True, timeout=60)
        times: list[float] = []
        for _ in range(3):
            st = time.perf_counter()
            r = subprocess.run([str(exe_out)], capture_output=True, text=True, timeout=60)
            dt = (time.perf_counter() - st) * 1000.0
            if r.returncode == 0:
                times.append(dt)
        return {
            "status": "ok",
            "compile_ms": round(compile_ms, 1),
            "binary_kb": size_kb,
            "exe_wall_median_ms": round(statistics.median(times), 3) if times else None,
            "exe_wall_min_ms": round(min(times), 3) if times else None,
        }


def _measure_warm_and_cold(inv: EngineInventory, engine: str, kernel_path: Path) -> dict[str, Any]:
    fn_name = kernel_path.stem
    with tempfile.TemporaryDirectory(prefix="nk_so_k_") as td:
        td_path = Path(td)
        copy_m_clean(kernel_path, td_path / kernel_path.name)
        if engine.startswith("runmat"):
            write_runmat_toml(td_path, compat="matlab", gpu=(engine == "runmat-gpu"), source_roots=["."])

        # Cold 1-shot run
        cold_drv = td_path / f"cold_{fn_name}.m"
        write_m_clean(cold_drv, f"c__ = {fn_name}();\nfprintf('__COLD__ %.12g\\n', c__);\n")
        try:
            c_rc, c_out, c_err, cold_wall_ms = run_engine_script(inv, engine, cold_drv, td_path, timeout_s=90)
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "error": "cold run timeout (90s)"}
        if c_rc != 0 or "__COLD__" not in c_out:
            err = ((c_err or c_out).strip().splitlines() or ["error"])[-1][:240]
            return {"status": "error", "error": err}

        # Warm calibrated run (warmup + calibration + 1..5 trials)
        warm_drv = td_path / f"warm_{fn_name}.m"
        warm_src = (
            f"chk = {fn_name}();\n"
            f"if isnan(chk), error('warmup NaN'); end\n"
            f"t_cal = tic;\n"
            f"chk2 = {fn_name}();\n"
            f"single_ms = toc(t_cal) * 1000.0;\n"
            f"if isnan(chk2), chk = NaN; end\n"
            f"if single_ms >= 2000.0\n"
            f"    iters = 1; trials = 1;\n"
            f"elseif single_ms >= 50.0\n"
            f"    iters = 1; trials = 3;\n"
            f"else\n"
            f"    iters = max(1, min(1000, round(20.0 / max(single_ms, 1e-4))));\n"
            f"    trials = 5;\n"
            f"end\n"
            f"samples = zeros(1, trials);\n"
            f"sink = 0.0;\n"
            f"for tr = 1:trials\n"
            f"    t0 = tic;\n"
            f"    for it = 1:iters\n"
            f"        v = {fn_name}();\n"
            f"        sink = sink + v;\n"
            f"    end\n"
            f"    samples(tr) = (toc(t0) * 1000.0) / iters;\n"
            f"end\n"
            f"if isnan(sink), chk = NaN; end\n"
            f"ss = sort(samples);\n"
            f"if trials == 5\n"
            f"    med_ms = ss(3);\n"
            f"    spread = ((ss(4) - ss(2)) / max(med_ms, 1e-9)) * 100.0;\n"
            f"elseif trials == 3\n"
            f"    med_ms = ss(2);\n"
            f"    spread = ((ss(3) - ss(1)) / max(med_ms, 1e-9)) * 100.0;\n"
            f"else\n"
            f"    med_ms = ss(1);\n"
            f"    spread = 0.0;\n"
            f"end\n"
            f"fprintf('__WARM__ %s %d %.6f %.6f %.2f %.12g\\n', '{fn_name}', iters, med_ms, ss(1), spread, chk);\n"
        )
        write_m_clean(warm_drv, warm_src)
        try:
            w_rc, w_out, w_err, _ = run_engine_script(inv, engine, warm_drv, td_path, timeout_s=150)
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "cold_wall_ms": round(cold_wall_ms, 2), "error": "warm run timeout (150s)"}

        for raw in w_out.splitlines():
            ln = raw.strip()
            if ln.startswith("__WARM__ "):
                parts = ln.split()
                return {
                    "status": "ok",
                    "cold_wall_ms": round(cold_wall_ms, 2),
                    "iters": int(parts[2]),
                    "warm_median_ms": round(float(parts[3]), 4),
                    "warm_min_ms": round(float(parts[4]), 4),
                    "spread_pct": round(float(parts[5]), 2),
                    "checksum": float(parts[6]),
                }

        err = ((w_err or w_out).strip().splitlines() or ["no __WARM__"])[-1][:240]
        return {"status": "error", "cold_wall_ms": round(cold_wall_ms, 2), "error": err}


def run_aot_pillar(
    inv: EngineInventory,
    engines: list[str] | None = None,
) -> dict[str, Any]:
    kernels = sorted(AOT_KERNELS_DIR.glob("k*.m"))
    if engines is None:
        engines = []
        if inv.numkit_exe:
            engines.extend(["numkit", "numkit-aot"])
        if inv.runmat_exe:
            engines.extend(["runmat-cpu", "runmat-aot"])
        if inv.matlab_exe:
            engines.append("matlab")

    out: dict[str, Any] = {
        "schema_version": 1,
        "kernels": [k.stem for k in kernels],
        "results": {k.stem: {} for k in kernels},
    }

    runmat_aot_blocked_msg: str | None = None

    for kpath in kernels:
        kname = kpath.stem
        print(f"[pillar4:aot] Benchmarking {kname}...", flush=True)
        for eng in engines:
            if eng == "numkit-aot":
                res = _measure_numkit_aot(inv, kpath)
                out["results"][kname][eng] = res
                if res["status"] == "ok":
                    print(
                        f"  numkit-aot : pure={res['pure_compute_ms']}ms, exe={res['exe_wall_median_ms']}ms, "
                        f"bin={res['binary_kb']}KB, compile={res['compile_ms']}ms",
                        flush=True,
                    )
                else:
                    print(f"  numkit-aot : {res['status']} ({res.get('error', '')})", flush=True)
            elif eng == "runmat-aot":
                if runmat_aot_blocked_msg is not None:
                    res = {"status": "compile_error", "error": runmat_aot_blocked_msg}
                else:
                    res = _probe_runmat_aot(inv, kpath)
                    if res["status"] == "compile_error" and "hdf5.lib" in res.get("error", ""):
                        runmat_aot_blocked_msg = res["error"]
                out["results"][kname][eng] = res
                print(f"  runmat-aot : {res['status']} ({res.get('error', '')[:120]})", flush=True)
            else:
                res = _measure_warm_and_cold(inv, eng, kpath)
                out["results"][kname][eng] = res
                if res["status"] == "ok":
                    print(
                        f"  {eng:<11}: warm={res['warm_median_ms']}ms (x{res['iters']}), "
                        f"cold={res['cold_wall_ms']}ms, chk={res['checksum']}",
                        flush=True,
                    )
                else:
                    print(f"  {eng:<11}: {res['status']} ({res.get('error', '')})", flush=True)

    return out
