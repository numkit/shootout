#!/usr/bin/env python3
"""
Pillar 6: Cold-Start Latency, Warm Process Wall Time & Peak Memory (RSS) Footprint.
Measures OS-level Peak Working Set / RSS (including child worker trees such as MATLAB -batch)
and end-to-end process latency across small CLI startup, scalar JIT loops, 20M single tensor,
and 1024x1024 dense LU factorization.
"""

from __future__ import annotations

import os
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

from .engines import (
    SHOOTOUT_ROOT,
    EngineInventory,
    m_quote,
    runmat_env,
    write_m_clean,
    write_runmat_toml,
)

WORKLOAD_ORDER = ["cli_startup", "jit_loop_rss", "tensor_f32_20m", "linalg_lu_1024"]

_WORKLOAD_SCRIPTS: dict[str, tuple[str, str]] = {
    "cli_startup": (
        "Minimal CLI hello world (startup + teardown latency)",
        "fprintf('__FP_OK__ 42\\n');\n",
    ),
    "jit_loop_rss": (
        "Scalar trig harmonic (200k) + Mandelbrot (120x120)",
        (
            "acc = 0.0; x = 0.125;\n"
            "for k = 1:200000\n"
            "    s = sin(x); c = cos(x);\n"
            "    acc = acc + (s * s - c * c) * 0.5 + x * 1e-6;\n"
            "    x = x + 0.000173;\n"
            "    if x > 3.141592653589793, x = x - 6.283185307179586; end\n"
            "end\n"
            "tot = 0.0; w = 120; h = 120; max_it = 96;\n"
            "for py = 1:h\n"
            "    y0 = -1.2 + 2.4 * double(py - 1) / double(h - 1);\n"
            "    for px = 1:w\n"
            "        x0 = -2.0 + 2.8 * double(px - 1) / double(w - 1);\n"
            "        zx = 0.0; zy = 0.0; it = 0;\n"
            "        while (zx * zx + zy * zy <= 4.0) && (it < max_it)\n"
            "            xt = zx * zx - zy * zy + x0;\n"
            "            zy = 2.0 * zx * zy + y0;\n"
            "            zx = xt; it = it + 1;\n"
            "        end\n"
            "        tot = tot + double(it);\n"
            "    end\n"
            "end\n"
            "fprintf('__FP_OK__ %.10g\\n', acc + tot * 1e-3);\n"
        ),
    ),
    "tensor_f32_20m": (
        "20M-element single-precision (80 MB) fused math + reduction",
        (
            "x = single(linspace(0, 4 * pi, 20000000));\n"
            "y = tanh(sin(x) .* exp(-x / single(10)) + single(0.1) .* cos(x));\n"
            "fprintf('__FP_OK__ %.8g\\n', double(mean(y, 'all')));\n"
        ),
    ),
    "linalg_lu_1024": (
        "1024x1024 double LU factorization",
        (
            "n = 1024;\n"
            "r = (1:n)' * 0.017; c = (1:n) * 0.031;\n"
            "D = sin(r + c) + 0.1 * cos(r - 2.0 * c) + (double(n) * 0.5) * eye(n);\n"
            "[L, U, p] = lu(D, 'vector');\n"
            "fprintf('__FP_OK__ %.8g\\n', U(1, 1) + L(end, 1) + double(p(1)));\n"
        ),
    ),
}


def _win32_peak_working_set_bytes(proc_handle: int) -> int:
    if sys.platform != "win32":
        return 0
    try:
        import ctypes
        import ctypes.wintypes as wt

        class PMC(ctypes.Structure):
            _fields_ = [
                ("cb", wt.DWORD),
                ("PageFaultCount", wt.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        pmc = PMC(cb=ctypes.sizeof(PMC))
        ok = ctypes.windll.kernel32.K32GetProcessMemoryInfo(
            wt.HANDLE(int(proc_handle)), ctypes.byref(pmc), pmc.cb
        )
        return int(pmc.PeakWorkingSetSize) if ok else 0
    except Exception:
        return 0


def run_with_peak_rss(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str],
    timeout_s: int = 60,
) -> tuple[int, str, str, float, float]:
    """Run cmd and return (rc, stdout, stderr, wall_ms, peak_rss_mb)."""
    try:
        import psutil  # type: ignore
    except ImportError:
        psutil = None

    t0 = time.perf_counter()
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    peak_tree_bytes = 0
    stop_evt = threading.Event()

    def _poll_rss() -> None:
        nonlocal peak_tree_bytes
        if psutil is None:
            return
        try:
            root = psutil.Process(proc.pid)
        except Exception:
            return
        while not stop_evt.is_set() and proc.poll() is None:
            try:
                total = root.memory_info().rss
                for ch in root.children(recursive=True):
                    try:
                        total += ch.memory_info().rss
                    except Exception:
                        pass
                if total > peak_tree_bytes:
                    peak_tree_bytes = total
            except Exception:
                break
            time.sleep(0.005)

    mon = threading.Thread(target=_poll_rss, daemon=True)
    mon.start()
    try:
        stdout, stderr = proc.communicate(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        stop_evt.set()
        if psutil is not None:
            try:
                root = psutil.Process(proc.pid)
                for ch in root.children(recursive=True):
                    ch.kill()
            except Exception:
                pass
        proc.kill()
        proc.communicate()
        mon.join(timeout=1.0)
        raise
    finally:
        stop_evt.set()
        mon.join(timeout=1.0)

    wall_ms = (time.perf_counter() - t0) * 1000.0
    win_peak = _win32_peak_working_set_bytes(getattr(proc, "_handle", 0))
    peak_bytes = max(peak_tree_bytes, win_peak)
    return proc.returncode, stdout, stderr, wall_ms, round(peak_bytes / (1024.0 * 1024.0), 2)


def _dir_size_mb(path: Path) -> float | None:
    if not path.exists():
        return None
    total = 0
    try:
        for p in path.rglob("*"):
            if p.is_file():
                total += p.stat().st_size
        return round(total / (1024.0 * 1024.0), 2)
    except Exception:
        return None


def _build_cmd_and_env(
    inv: EngineInventory,
    engine: str,
    script_path: Path,
    td_path: Path,
) -> tuple[list[str], dict[str, str]]:
    env = os.environ.copy()
    if engine == "numkit":
        assert inv.numkit_exe is not None
        return [str(inv.numkit_exe), str(script_path)], env
    if engine in ("runmat-cpu", "runmat-gpu"):
        assert inv.runmat_exe is not None
        toml = td_path / "runmat.toml"
        env = runmat_env(inv, {"RUNMAT_CONFIG": str(toml)})
        return [str(inv.runmat_exe), "--config", str(toml), "run", str(script_path)], env
    if engine == "matlab":
        assert inv.matlab_exe is not None
        return [str(inv.matlab_exe), "-batch", f"run({m_quote(str(script_path))})"], env
    raise ValueError(f"Unsupported footprint engine '{engine}'")


def _measure_aot_workload(inv: EngineInventory, wname: str, source: str, td_path: Path) -> dict[str, Any]:
    if wname not in ("cli_startup", "jit_loop_rss"):
        return {"status": "n/a", "note": "scalar/kernel AOT only"}
    assert inv.numkit_exe is not None
    exe_ext = ".exe" if sys.platform == "win32" else ""
    src = td_path / f"{wname}_aot.m"
    exe_out = td_path / f"{wname}_aot{exe_ext}"
    write_m_clean(src, source)
    t0 = time.perf_counter()
    c_proc = subprocess.run(
        [str(inv.numkit_exe), "build", str(src), "-o", str(exe_out)],
        cwd=str(td_path),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    compile_ms = (time.perf_counter() - t0) * 1000.0
    if c_proc.returncode != 0 or not exe_out.is_file():
        err = ((c_proc.stderr or c_proc.stdout).strip().splitlines() or ["build failed"])[-1][:200]
        return {"status": "error", "compile_ms": round(compile_ms, 1), "error": err}

    size_kb = round(exe_out.stat().st_size / 1024.0, 1)
    times: list[float] = []
    rss_vals: list[float] = []
    env = os.environ.copy()
    for _ in range(5):
        rc, out, err, wall_ms, peak_mb = run_with_peak_rss([str(exe_out)], td_path, env, timeout_s=30)
        if rc != 0 or "__FP_OK__" not in out:
            return {"status": "error", "binary_kb": size_kb, "error": (err or out).strip()[-200:]}
        times.append(wall_ms)
        rss_vals.append(peak_mb)

    return {
        "status": "ok",
        "runs": len(times),
        "compile_ms": round(compile_ms, 1),
        "binary_kb": size_kb,
        "cold_ms": round(times[0], 2),
        "warm_median_ms": round(statistics.median(times[1:]), 2) if len(times) > 1 else round(times[0], 2),
        "peak_rss_mb": round(max(rss_vals), 2),
        "median_rss_mb": round(statistics.median(rss_vals), 2),
    }


def run_footprint_pillar(
    inv: EngineInventory,
    engines: list[str] | None = None,
) -> dict[str, Any]:
    if engines is None:
        engines = []
        if inv.numkit_exe:
            engines.extend(["numkit", "numkit-aot"])
        if inv.runmat_exe:
            engines.extend(["runmat-cpu", "runmat-gpu"])
        if inv.matlab_exe:
            engines.append("matlab")

    dist_info: dict[str, Any] = {}
    if inv.numkit_exe:
        dist_info["numkit_bin_mb"] = round(inv.numkit_exe.stat().st_size / (1024.0 * 1024.0), 2)
    if inv.runmat_exe:
        rm_bin_mb = round(inv.runmat_exe.stat().st_size / (1024.0 * 1024.0), 2)
        rm_root = inv.runmat_exe.parent.parent
        rm_dir_mb = _dir_size_mb(rm_root) if rm_root.name in ("runmat", ".runmat") else None
        dist_info["runmat_bin_mb"] = rm_bin_mb
        if rm_dir_mb is not None:
            dist_info["runmat_install_mb"] = rm_dir_mb

    out: dict[str, Any] = {
        "schema_version": 1,
        "workloads": {k: _WORKLOAD_SCRIPTS[k][0] for k in WORKLOAD_ORDER},
        "distribution": dist_info,
        "engines": {},
    }

    for eng in engines:
        print(f"[pillar6:footprint] Measuring {eng}...", flush=True)
        t_eng = time.perf_counter()
        eng_rows: dict[str, dict[str, Any]] = {}

        with tempfile.TemporaryDirectory(prefix="nk_so_fp_") as td:
            td_path = Path(td)
            if eng.startswith("runmat"):
                write_runmat_toml(td_path, compat="matlab", gpu=(eng == "runmat-gpu"), source_roots=["."])

            for wname in WORKLOAD_ORDER:
                _, code = _WORKLOAD_SCRIPTS[wname]
                if eng == "numkit-aot":
                    res = _measure_aot_workload(inv, wname, code, td_path)
                    if wname == "cli_startup" and res.get("status") == "ok":
                        out["distribution"]["numkit_aot_sample_kb"] = res["binary_kb"]
                    eng_rows[wname] = res
                    if res["status"] == "ok":
                        print(
                            f"  [{eng:<10}] {wname:<16}: cold={res['cold_ms']:7.1f}ms  "
                            f"warm={res['warm_median_ms']:7.1f}ms  peak_rss={res['peak_rss_mb']:6.2f}MB  "
                            f"bin={res.get('binary_kb', '?')}KB",
                            flush=True,
                        )
                    else:
                        print(f"  [{eng:<10}] {wname:<16}: {res['status']}", flush=True)
                    continue

                sc = td_path / f"{wname}.m"
                write_m_clean(sc, code)
                cmd, env = _build_cmd_and_env(inv, eng, sc, td_path)
                times: list[float] = []
                rss_vals: list[float] = []
                status = "ok"
                err_msg = ""

                try:
                    rc, sout, serr, cold_ms, cold_rss = run_with_peak_rss(cmd, td_path, env, timeout_s=60)
                    if rc != 0 or "__FP_OK__" not in sout:
                        status = "error"
                        err_msg = ((serr or sout).strip().splitlines() or [f"exit={rc}"])[-1][:220]
                    else:
                        times.append(cold_ms)
                        rss_vals.append(cold_rss)
                        # Choose warm repetition budget based on cold duration
                        if eng == "matlab":
                            n_warm = 1
                        elif cold_ms > 4000.0:
                            n_warm = 1 if wname == "cli_startup" else 0
                        else:
                            n_warm = 4 if wname == "cli_startup" else 2
                        for _ in range(n_warm):
                            rc_w, out_w, err_w, ms_w, rss_w = run_with_peak_rss(cmd, td_path, env, timeout_s=60)
                            if rc_w == 0 and "__FP_OK__" in out_w:
                                times.append(ms_w)
                                rss_vals.append(rss_w)
                except subprocess.TimeoutExpired:
                    status = "timeout"
                    err_msg = "timeout (60s)"

                if status == "ok" and times:
                    warm_med = statistics.median(times[1:]) if len(times) > 1 else times[0]
                    eng_rows[wname] = {
                        "status": "ok",
                        "runs": len(times),
                        "cold_ms": round(times[0], 2),
                        "warm_median_ms": round(warm_med, 2),
                        "peak_rss_mb": round(max(rss_vals), 2),
                        "median_rss_mb": round(statistics.median(rss_vals), 2),
                    }
                    r = eng_rows[wname]
                    print(
                        f"  [{eng:<10}] {wname:<16}: cold={r['cold_ms']:7.1f}ms  "
                        f"warm={r['warm_median_ms']:7.1f}ms  peak_rss={r['peak_rss_mb']:7.2f}MB (n={r['runs']})",
                        flush=True,
                    )
                else:
                    eng_rows[wname] = {"status": status, "error": err_msg}
                    print(f"  [{eng:<10}] {wname:<16}: {status} ({err_msg})", flush=True)

        out["engines"][eng] = {
            "wall_seconds": round(time.perf_counter() - t_eng, 2),
            "workloads": eng_rows,
        }

    return out
