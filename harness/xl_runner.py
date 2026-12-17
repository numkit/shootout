#!/usr/bin/env python3
"""
Pillar 5: XL Tensor, Matrix, and GPU-Territory Workload Shootout.
Executes 7 heavy array/matrix/GPU-friendly `.m` workloads (17 measurement points)
sequentially across NumKit, RunMat CPU, RunMat GPU (wgpu), and MATLAB R2025b,
with automatic per-entrypoint isolation if one sub-workload fails in an engine.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from .engines import (
    SHOOTOUT_ROOT,
    EngineInventory,
    copy_m_clean,
    run_engine_script,
    write_m_clean,
    write_runmat_toml,
)

XL_DIR = SHOOTOUT_ROOT / "suites" / "xl_workloads"


def _parse_xl_rows(stdout: str) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    for raw in stdout.splitlines():
        ln = raw.strip()
        if not ln.startswith("__SHOOTOUT_XL__ "):
            continue
        parts = ln.split()
        if len(parts) < 8:
            continue
        _, op_id, tier, shape_desc, med_s, min_s, spread_s, chk_s = parts[:8]
        key = f"{op_id}/{tier}"
        chk_val = None if chk_s in ("NaN", "nan") else float(chk_s)
        rows[key] = {
            "op": op_id,
            "tier": tier,
            "shape": shape_desc,
            "median_ms": round(float(med_s), 4),
            "min_ms": round(float(min_s), 4),
            "spread_pct": round(float(spread_s), 2),
            "checksum": chk_val,
        }
    return rows


def _split_top_calls(script_path: Path) -> tuple[list[str], str]:
    """Split a top-level script into individual `run_*` call lines + trailing function definitions."""
    lines = script_path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    fn_start = len(lines)
    for i, ln in enumerate(lines):
        if re.match(r"^\s*function\b", ln):
            fn_start = i
            break
    calls = [
        ln.strip()
        for ln in lines[:fn_start]
        if ln.strip() and not ln.strip().startswith("%")
    ]
    fn_tail = "\n".join(lines[fn_start:]) + "\n"
    return calls, fn_tail


def _run_xl_file(inv: EngineInventory, engine: str, xl_path: Path) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    collected: dict[str, dict[str, Any]] = {}
    errors: dict[str, str] = {}
    calls, fn_tail = _split_top_calls(xl_path)

    with tempfile.TemporaryDirectory(prefix="nk_so_xl_") as td:
        td_path = Path(td)
        if engine.startswith("runmat"):
            write_runmat_toml(td_path, compat="matlab", gpu=(engine == "runmat-gpu"), source_roots=["."])
        sc = td_path / xl_path.name
        copy_m_clean(xl_path, sc)

        whole_ok = False
        try:
            rc, stdout, stderr, _ = run_engine_script(inv, engine, sc, td_path, timeout_s=120)
            got = _parse_xl_rows(stdout)
            collected.update(got)
            if rc == 0 and len(got) >= len(calls):
                whole_ok = True
            elif rc != 0:
                err_msg = ((stderr or stdout).strip().splitlines() or [f"exit={rc}"])[-1][:240]
                errors[xl_path.stem] = err_msg
        except subprocess.TimeoutExpired:
            errors[xl_path.stem] = "timeout (120s)"

        if not whole_ok and len(calls) > 1:
            for ci, call_line in enumerate(calls):
                sub_path = td_path / f"{xl_path.stem}_sub{ci}.m"
                write_m_clean(sub_path, call_line + "\n\n" + fn_tail)
                try:
                    s_rc, s_out, s_err, _ = run_engine_script(inv, engine, sub_path, td_path, timeout_s=90)
                    sgot = _parse_xl_rows(s_out)
                    collected.update(sgot)
                    if s_rc != 0 or not sgot:
                        em = ((s_err or s_out).strip().splitlines() or [f"exit={s_rc}"])[-1][:220]
                        errors[f"{xl_path.stem}:{call_line}"] = em
                except subprocess.TimeoutExpired:
                    errors[f"{xl_path.stem}:{call_line}"] = "timeout (90s)"

    return collected, errors


def run_xl_pillar(
    inv: EngineInventory,
    engines: list[str] | None = None,
    xl_filter: str | None = None,
) -> dict[str, Any]:
    xl_files = sorted(XL_DIR.glob("xl*.m"))
    if xl_filter:
        tokens = [tok.strip().lower() for tok in xl_filter.split(",") if tok.strip()]
        xl_files = [p for p in xl_files if any(t in p.stem.lower() for t in tokens)]
    if engines is None:
        engines = []
        if inv.numkit_exe:
            engines.append("numkit")
        if inv.runmat_exe:
            engines.extend(["runmat-cpu", "runmat-gpu"])
        if inv.matlab_exe:
            engines.append("matlab")

    out: dict[str, Any] = {
        "schema_version": 1,
        "workloads": [p.stem for p in xl_files],
        "engines": {},
    }

    for eng in engines:
        print(f"[pillar5:xl] Running {len(xl_files)} XL workloads on {eng}...", flush=True)
        t0 = time.perf_counter()
        eng_rows: dict[str, dict[str, Any]] = {}
        eng_errors: dict[str, str] = {}

        for xp in xl_files:
            rows, errs = _run_xl_file(inv, eng, xp)
            eng_rows.update(rows)
            eng_errors.update(errs)
            for k, v in sorted(rows.items()):
                print(
                    f"  [{eng:<10}] {k:<28} ({v['shape']:<14}): {v['median_ms']:8.2f} ms (chk={v['checksum']})",
                    flush=True,
                )
            for ek, ev in errs.items():
                if not rows or ":" in ek:
                    print(f"  [{eng:<10}] {ek}: ERR {ev}", flush=True)

        wall_s = round(time.perf_counter() - t0, 2)
        out["engines"][eng] = {
            "wall_seconds": wall_s,
            "points_completed": len(eng_rows),
            "rows": eng_rows,
            "errors": eng_errors,
        }

    return out
