#!/usr/bin/env python3
"""
Standalone, cross-platform runner for `repros/` (requires zero NumKit or MATLAB install).
Can be invoked directly (`python repros/run_repros.py --runmat-exe ...`) or via `python shootout.py repro`.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPROS_DIR = Path(__file__).resolve().parent
SHOOTOUT_ROOT = REPROS_DIR.parent
_EXE = ".exe" if sys.platform == "win32" else ""

if str(SHOOTOUT_ROOT) not in sys.path:
    sys.path.insert(0, str(SHOOTOUT_ROOT))


def _default_runmat() -> Path | None:
    cands = [
        SHOOTOUT_ROOT / ".tools" / "runmat" / "bin" / f"runmat{_EXE}",
        Path.home() / ".runmat" / "bin" / f"runmat{_EXE}",
        Path.home() / ".cargo" / "bin" / f"runmat{_EXE}",
    ]
    for c in cands:
        if c.is_file():
            return c.resolve()
    w = shutil.which("runmat")
    return Path(w).resolve() if w else None


def _runmat_env() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("RUNMAT_AOT_CACHE_DIR", str(SHOOTOUT_ROOT / ".tools" / "runmat" / "aot-cache"))
    env.setdefault("RUNMAT_USER_SETTINGS", str(SHOOTOUT_ROOT / ".tools" / "runmat" / "user-settings.json"))
    return env


def _extract_score(stdout: str) -> str | None:
    for ln in reversed(stdout.splitlines()):
        m = re.search(r"__REPRO_SCORE__\s+\S+\s+(\d+/\d+)", ln)
        if m:
            return m.group(1)
    return None


def _first_err_line(stdout: str, stderr: str) -> str:
    lines = [ln.strip() for ln in (stderr + "\n" + stdout).splitlines() if ln.strip()]
    return lines[-1][:110] if lines else ""


def _exec_script(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str],
    timeout_s: int,
) -> tuple[str, float, str, str]:
    t0 = time.perf_counter()
    try:
        p = subprocess.run(
            cmd,
            cwd=str(cwd),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
        )
        dt_ms = (time.perf_counter() - t0) * 1000.0
        return ("ok" if p.returncode == 0 else f"exit={p.returncode}"), dt_ms, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return f"timeout({timeout_s}s)", timeout_s * 1000.0, "", ""


def run_all_repros(
    *,
    runmat_exe: Path | None = None,
    numkit_exe: Path | None = None,
    timeout_s: int = 60,
    filter_sub: str | None = None,
) -> int:
    if runmat_exe is None and numkit_exe is None:
        print("No engines found. Pass --runmat-exe or run scripts/setup_runmat.py first.")
        return 1

    rm_env = _runmat_env()
    cpu_cfg = REPROS_DIR / "runmat_cpu.toml"
    gpu_cfg = REPROS_DIR / "runmat_gpu.toml"

    # (script_name, modes_for_runmat)
    cases = [
        ("01_core_language_checks.m", ["cpu"]),
        ("02_syntax_and_compiler_bugs.m", ["cpu"]),
        ("02b_compiler_varargout.m", ["cpu"]),
        ("02c_compiler_stack_depth.m", ["cpu"]),
        ("02d_compiler_args_defaults.m", ["cpu"]),
        ("03_oop_classdef_checks.m", ["cpu"]),
        ("03b_vm_scoping_raii_args.m", ["cpu"]),
        ("03c_core_types_sparse_text.m", ["cpu"]),
        ("04_jit_scalar_loops.m", ["cpu"]),
        ("05_jit_stencil_fdtd.m", ["cpu"]),
        ("06_xl_ewise_and_linalg.m", ["cpu", "gpu"]),
        ("07_xl_wgpu_monte_carlo.m", ["cpu", "gpu"]),
        ("07b_xl_pure_f32_gpu_mlp_stencil.m", ["cpu", "gpu"]),
        ("07c_xl_4k_image_f32.m", ["cpu", "gpu"]),
        ("08_aot_compile_minimal.m", ["compile"]),
    ]
    if filter_sub:
        toks = [t.strip().lower() for t in filter_sub.split(",") if t.strip()]
        cases = [c for c in cases if any(tok in c[0].lower() for tok in toks)]

    if runmat_exe is not None:
        ver_out = subprocess.run([str(runmat_exe), "--version"], env=rm_env, capture_output=True, text=True).stdout.strip()
        ver = ver_out.splitlines()[0].strip() if ver_out else runmat_exe.name
        print(f"=== RunMat Repro Pack ({ver}) ===")
        print(f"{'Script / Mode':38s} {'Status':14s} {'Wall':>10s} {'Score':>8s}  {'Note'}")
        print("-" * 105)
        for script_name, modes in cases:
            script = REPROS_DIR / script_name
            for mode in modes:
                if mode == "compile":
                    with tempfile.TemporaryDirectory(prefix="rm_repro_aot_") as td:
                        out_bin = Path(td) / f"aot_min{_EXE}"
                        cfg_copy = Path(td) / "runmat.toml"
                        shutil.copy2(cpu_cfg, cfg_copy)
                        cmd = [str(runmat_exe), "--config", str(cfg_copy), "compile", str(script), "-o", str(out_bin)]
                        st, dt_ms, out, err = _exec_script(cmd, Path(td), rm_env, timeout_s)
                        if st == "ok" and out_bin.is_file():
                            status = "PASS"
                            note = f"built {out_bin.stat().st_size // 1024} KB"
                        else:
                            status = "FAIL"
                            note = _first_err_line(out, err)
                        print(f"{script_name + ' [compile]':38s} {status:14s} {dt_ms:8.1f}ms {'—':>8s}  {note}")
                    continue

                cfg = gpu_cfg if mode == "gpu" else cpu_cfg
                env = dict(rm_env)
                env["RUNMAT_CONFIG"] = str(cfg)
                cmd = [str(runmat_exe), "--config", str(cfg), "run", str(script)]
                st, dt_ms, out, err = _exec_script(cmd, REPROS_DIR, env, timeout_s)
                score = _extract_score(out) or "—"
                if st.startswith("timeout"):
                    status = st
                    note = "exceeded timeout"
                elif st != "ok":
                    status = f"ERR ({st})"
                    note = _first_err_line(out, err)
                else:
                    p_cnt, t_cnt = score.split("/") if "/" in score else ("0", "1")
                    status = "PASS" if p_cnt == t_cnt else "MISMATCH"
                    fails = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("FAIL ")]
                    note = f"{len(fails)} failed subcheck(s)" if fails else ""
                print(f"{script_name + ' [' + mode + ']':38s} {status:14s} {dt_ms:8.1f}ms {score:>8s}  {note}")

    if numkit_exe is not None:
        nk_ver_out = subprocess.run([str(numkit_exe), "--version"], capture_output=True, text=True).stdout.strip()
        nk_ver = nk_ver_out.splitlines()[0].strip() if nk_ver_out else numkit_exe.name
        print(f"\n=== Reference Check ({nk_ver}) ===")
        print(f"{'Script / Mode':38s} {'Status':14s} {'Wall':>10s} {'Score':>8s}  {'Note'}")
        print("-" * 105)
        for script_name, _modes in cases:
            script = REPROS_DIR / script_name
            if script_name == "08_aot_compile_minimal.m":
                with tempfile.TemporaryDirectory(prefix="nk_repro_aot_") as td:
                    out_bin = Path(td) / f"aot_min{_EXE}"
                    cmd = [str(numkit_exe), "build", str(script), "-o", str(out_bin)]
                    st, dt_ms, out, err = _exec_script(cmd, Path(td), os.environ.copy(), timeout_s)
                    if st == "ok" and out_bin.is_file():
                        r = subprocess.run([str(out_bin)], capture_output=True, text=True, timeout=15)
                        val = r.stdout.strip()
                        ok = r.returncode == 0 and abs(float(val) - 889.63264407) < 1e-6
                        print(f"{script_name + ' [build]':38s} {'PASS' if ok else 'FAIL':14s} {dt_ms:8.1f}ms {'1/1' if ok else '0/1':>8s}  chk={val}")
                    else:
                        print(f"{script_name + ' [build]':38s} {'FAIL':14s} {dt_ms:8.1f}ms {'0/1':>8s}  {_first_err_line(out, err)}")
                continue

            cmd = [str(numkit_exe), str(script)]
            st, dt_ms, out, err = _exec_script(cmd, REPROS_DIR, os.environ.copy(), timeout_s)
            score = _extract_score(out) or "—"
            p_cnt, t_cnt = score.split("/") if "/" in score else ("0", "1")
            ok = (st == "ok" and p_cnt == t_cnt)
            note = "" if ok else _first_err_line(out, err)
            print(f"{script_name:38s} {'PASS' if ok else 'FAIL':14s} {dt_ms:8.1f}ms {score:>8s}  {note}")

    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Run standalone Core MATLAB repros on RunMat (and optionally NumKit)")
    ap.add_argument("--runmat-exe", default=None, help="Path to runmat binary")
    ap.add_argument("--numkit-exe", default=None, help="Optional path to numkit binary")
    ap.add_argument("--timeout", type=int, default=60, help="Per-script timeout in seconds (default: 60)")
    ap.add_argument("--filter", default=None, help="Comma-separated script filter (e.g. 02d,03b,07b)")
    args = ap.parse_args()

    rm = Path(args.runmat_exe).resolve() if args.runmat_exe else _default_runmat()
    nk = Path(args.numkit_exe).resolve() if args.numkit_exe else None
    return run_all_repros(runmat_exe=rm, numkit_exe=nk, timeout_s=args.timeout, filter_sub=args.filter)


if __name__ == "__main__":
    raise SystemExit(main())
