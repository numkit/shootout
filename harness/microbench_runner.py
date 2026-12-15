#!/usr/bin/env python3
"""
Pillar 3: Multi-Size (S/M/L) Atomic Micro-Benchmark Runner.
Runs `core_perf.m` (42 ops x 3 tiers = 126 pts) and `toolbox_perf.m` (27 ops x 3 tiers = 81 pts)
sequentially across NumKit, RunMat CPU, RunMat GPU, and local MATLAB R2025b (with automatic
per-op isolation when an engine fails whole-file compilation or errors mid-category).
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from .engines import (
    EngineInventory,
    copy_m_clean,
    run_engine_script,
    write_m_clean,
    write_runmat_toml,
)

CORE_CATEGORIES = [
    "vm_loops",
    "oop_containers",
    "indexing_mem",
    "ewise_math",
    "data_text",
    "linalg_dense",
    "sparse_fft_ode_str",
]

TOOLBOX_CATEGORIES = [
    "signal",
    "stats",
    "image",
    "comm",
    "control",
    "wavelet",
    "audio",
    "optim",
    "cas",
]

CHK_TOL = 1e-6


def _parse_nkp_rows(stdout: str) -> dict[str, dict[str, Any]]:
    ops: dict[str, dict[str, Any]] = {}
    for raw in stdout.splitlines():
        ln = raw.strip()
        if not ln.startswith("__NKP_ROW__ "):
            continue
        parts = ln.split()
        if len(parts) < 10:
            continue
        _, cat, op, tier, shape_desc, iters_s, med_s, min_s, spread_s, chk_s = parts[:10]
        key = f"{cat}/{op}"
        entry = ops.setdefault(key, {"category": cat, "op": op, "tiers": {}})
        chk_val = None if chk_s in ("NaN", "nan") else float(chk_s)
        entry["tiers"][tier] = {
            "shape": shape_desc,
            "iters": int(iters_s),
            "median_ms": round(float(med_s), 6),
            "min_ms": round(float(min_s), 6),
            "spread_pct": round(float(spread_s), 2),
            "checksum": chk_val,
            "checksum_nan": chk_val is None,
        }
    return ops


def _extract_op_blocks_and_funcs(perf_file: Path) -> tuple[list[tuple[str, str, str]], dict[str, str]]:
    """Parse `core_perf.m` / `toolbox_perf.m` into per-op blocks and local functions."""
    lines = perf_file.read_text(encoding="utf-8-sig", errors="replace").splitlines()

    # Locate top-level functions (0-indented `function `)
    fn_starts: list[tuple[int, str]] = []
    for idx, ln in enumerate(lines):
        m = re.match(r"^function\s+(?:(?:\[[^\]]*\]|\w+)\s*=\s*)?(\w+)\s*\(", ln)
        if m:
            fn_starts.append((idx, m.group(1)))

    funcs: dict[str, str] = {}
    for i, (start_idx, fname) in enumerate(fn_starts):
        end_idx = fn_starts[i + 1][0] if i + 1 < len(fn_starts) else len(lines)
        funcs[fname] = "\n".join(lines[start_idx:end_idx]).rstrip() + "\n"

    # Extract `if should_run('cat/op', filter_sub)` blocks from main function body
    main_body_lines = funcs[fn_starts[0][1]].splitlines()
    blocks: list[tuple[str, str, str]] = []
    i = 0
    while i < len(main_body_lines):
        m = re.match(r"^\s*if\s+should_run\(\s*'([^']+)'\s*,\s*filter_sub\s*\)", main_body_lines[i])
        if m:
            full_id = m.group(1)
            cat, op = full_id.split("/", 1)
            indent = len(main_body_lines[i]) - len(main_body_lines[i].lstrip())
            j = i + 1
            body: list[str] = []
            while j < len(main_body_lines):
                cur = main_body_lines[j]
                cur_indent = len(cur) - len(cur.lstrip())
                if cur.strip() == "end" and cur_indent == indent:
                    break
                body.append(cur)
                j += 1
            blocks.append((cat, op, "\n".join(body)))
            i = j + 1
        else:
            i += 1

    return blocks, funcs


def _collect_reachable_funcs(root_code: str, funcs: dict[str, str]) -> list[str]:
    needed: list[str] = []
    seen: set[str] = set()
    queue = [root_code]
    while queue:
        src = queue.pop(0)
        tokens = set(re.findall(r"\b([A-Za-z_]\w*)\b", src))
        for fname, fsrc in funcs.items():
            if fname in ("core_perf", "toolbox_perf", "should_run"):
                continue
            if fname in tokens and fname not in seen:
                seen.add(fname)
                needed.append(fname)
                queue.append(fsrc)
    return needed


def _stage_bench_dir(td_path: Path, bench_dir: Path, engine: str) -> None:
    for p in bench_dir.glob("*.m"):
        copy_m_clean(p, td_path / p.name)
    if engine.startswith("runmat"):
        write_runmat_toml(
            td_path,
            compat="matlab",
            gpu=(engine == "runmat-gpu"),
            source_roots=["."],
        )


def _run_whole_category(
    inv: EngineInventory,
    engine: str,
    suite_name: str,
    cat: str,
    bench_dir: Path,
    timeout_s: int = 120,
) -> tuple[dict[str, dict[str, Any]], str]:
    fn_name = "core_perf" if suite_name == "core" else "toolbox_perf"
    with tempfile.TemporaryDirectory(prefix="nk_so_mb_") as td:
        td_path = Path(td)
        _stage_bench_dir(td_path, bench_dir, engine)
        drv = td_path / f"drv_{suite_name}_{cat}.m"
        write_m_clean(drv, f"{fn_name}('{cat}', [true, true, true]);\n")
        try:
            rc, stdout, stderr, _ = run_engine_script(inv, engine, drv, td_path, timeout_s=timeout_s)
        except subprocess.TimeoutExpired:
            return {}, f"timeout ({timeout_s}s)"
        ops = _parse_nkp_rows(stdout)
        err = ""
        if rc != 0 or not ops:
            combined = (stderr or stdout).strip().splitlines()
            err = combined[-1][:240] if combined else f"exit={rc}"
        return ops, err


def _run_isolated_op(
    inv: EngineInventory,
    engine: str,
    cat: str,
    op: str,
    block_body: str,
    funcs: dict[str, str],
    bench_dir: Path,
    timeout_s: int = 40,
) -> tuple[dict[str, dict[str, Any]], str]:
    with tempfile.TemporaryDirectory(prefix="nk_so_mb_op_") as td:
        td_path = Path(td)
        _stage_bench_dir(td_path, bench_dir, engine)
        helper_names = _collect_reachable_funcs(block_body + "\nrun_point", funcs)
        # Ensure `run_point` is included
        if "run_point" not in helper_names and "run_point" in funcs:
            helper_names.insert(0, "run_point")
        parts = [
            "tier_names = {'S', 'M', 'L'};",
            "tier_mask = [true, true, true];",
            block_body,
            "",
        ]
        for hn in helper_names:
            parts.append(funcs[hn])
        op_script = td_path / f"op_{cat}_{op}.m"
        write_m_clean(op_script, "\n".join(parts) + "\n")
        try:
            rc, stdout, stderr, _ = run_engine_script(inv, engine, op_script, td_path, timeout_s=timeout_s)
        except subprocess.TimeoutExpired:
            return {}, f"timeout ({timeout_s}s)"
        ops = _parse_nkp_rows(stdout)
        err = ""
        if rc != 0 or not ops:
            combined = (stderr or stdout).strip().splitlines()
            err = combined[-1][:240] if combined else f"exit={rc}"
        return ops, err


def check_chk(ref_tier: dict[str, Any], cur_tier: dict[str, Any]) -> bool:
    if ref_tier.get("checksum_nan") or cur_tier.get("checksum_nan"):
        return bool(ref_tier.get("checksum_nan")) == bool(cur_tier.get("checksum_nan"))
    rc = ref_tier.get("checksum")
    cc = cur_tier.get("checksum")
    if rc is None or cc is None:
        return rc is None and cc is None
    return abs(rc - cc) <= CHK_TOL * max(1.0, abs(rc), abs(cc))


def run_microbench_pillar(
    inv: EngineInventory,
    engines: list[str] | None = None,
    suites: list[str] | None = None,
) -> dict[str, Any]:
    bench_dir = inv.conformance_dir / "bench"
    if suites is None:
        suites = ["core", "toolboxes"]
    if engines is None:
        engines = []
        if inv.numkit_exe:
            engines.append("numkit")
        if inv.runmat_exe:
            engines.append("runmat-cpu")
        if inv.matlab_exe:
            engines.append("matlab")

    out: dict[str, Any] = {
        "schema_version": 1,
        "suites": {},
    }

    for suite_name in suites:
        perf_file = bench_dir / ("core_perf.m" if suite_name == "core" else "toolbox_perf.m")
        cats = CORE_CATEGORIES if suite_name == "core" else TOOLBOX_CATEGORIES
        blocks, funcs = _extract_op_blocks_and_funcs(perf_file)
        expected_by_cat: dict[str, list[tuple[str, str]]] = {}
        for cat, op, body in blocks:
            expected_by_cat.setdefault(cat, []).append((op, body))

        suite_data: dict[str, Any] = {
            "expected_ops": len(blocks),
            "engines": {},
        }

        for eng in engines:
            # Run runmat-gpu and live matlab primarily on core (and numkit/runmat-cpu on both)
            if suite_name == "toolboxes" and eng in ("runmat-gpu",):
                continue

            print(f"[pillar3:microbench] Running {suite_name} ({len(blocks)} ops) on {eng}...", flush=True)
            t0 = time.perf_counter()
            eng_ops: dict[str, dict[str, Any]] = {}
            eng_errors: dict[str, str] = {}

            if eng == "matlab":
                # Single MATLAB invocation for the entire suite saves JVM/startup overhead
                fn_name = "core_perf" if suite_name == "core" else "toolbox_perf"
                with tempfile.TemporaryDirectory(prefix="nk_so_ml_") as td:
                    td_path = Path(td)
                    _stage_bench_dir(td_path, bench_dir, eng)
                    drv = td_path / f"drv_{suite_name}.m"
                    write_m_clean(drv, f"{fn_name}('', [true, true, true]);\n")
                    rc, stdout, stderr, _ = run_engine_script(inv, eng, drv, td_path, timeout_s=480)
                    eng_ops.update(_parse_nkp_rows(stdout))
                    if rc != 0 and not eng_ops:
                        eng_errors["_suite"] = (stderr or stdout)[-300:]
            else:
                for cat in cats:
                    skip_whole = (
                        eng.startswith("runmat")
                        and (suite_name == "toolboxes" or cat in ("vm_loops", "oop_containers"))
                    )
                    if skip_whole:
                        cat_ops, cat_err = {}, "isolated"
                    else:
                        cat_ops, cat_err = _run_whole_category(
                            inv, eng, suite_name, cat, bench_dir,
                            timeout_s=60 if eng.startswith("runmat") else 120,
                        )
                    eng_ops.update(cat_ops)
                    expected_ops = expected_by_cat.get(cat, [])
                    missing = [(op, body) for op, body in expected_ops if f"{cat}/{op}" not in eng_ops]
                    if missing:
                        # Isolate missing operations individually
                        for op, body in missing:
                            op_res, op_err = _run_isolated_op(
                                inv, eng, cat, op, body, funcs, bench_dir,
                                timeout_s=25 if eng.startswith("runmat") else 40,
                            )
                            if op_res:
                                eng_ops.update(op_res)
                            elif op_err:
                                eng_errors[f"{cat}/{op}"] = op_err
                            elif cat_err:
                                eng_errors[f"{cat}/{op}"] = cat_err
                    done_in_cat = sum(1 for op, _ in expected_ops if f"{cat}/{op}" in eng_ops)
                    print(
                        f"  [{suite_name}/{eng}] {cat}: {done_in_cat}/{len(expected_ops)} ops",
                        flush=True,
                    )

            wall_s = round(time.perf_counter() - t0, 2)
            pts = sum(len(v.get("tiers", {})) for v in eng_ops.values())
            print(
                f"[pillar3:microbench] {suite_name}/{eng}: {len(eng_ops)}/{len(blocks)} ops ({pts} pts) "
                f"in {wall_s}s (errors={len(eng_errors)})",
                flush=True,
            )
            suite_data["engines"][eng] = {
                "wall_seconds": wall_s,
                "ops_completed": len(eng_ops),
                "points_completed": pts,
                "operations": eng_ops,
                "errors": eng_errors,
            }

        # Fill any missing baseline operations from committed MATLAB R2025b baseline JSON
        base_name = "matlab_r2025b.json" if suite_name == "core" else "matlab_r2025b_toolboxes.json"
        base_path = inv.conformance_dir / "benchmarks" / base_name
        if base_path.is_file():
            bdoc = json.loads(base_path.read_text(encoding="utf-8"))
            bops: dict[str, dict[str, Any]] = {}
            for k, v in bdoc.get("operations", {}).items():
                tiers_conv = {}
                for tn, tv in v.get("tiers", {}).items():
                    cval = tv.get("checksum")
                    is_nan = cval is None or (isinstance(cval, float) and math.isnan(cval))
                    tiers_conv[tn] = {
                        **tv,
                        "checksum": None if is_nan else cval,
                        "checksum_nan": is_nan,
                    }
                bops[k] = {"category": v["category"], "op": v["op"], "tiers": tiers_conv}
            if "matlab" not in suite_data["engines"]:
                suite_data["engines"]["matlab_baseline"] = {
                    "wall_seconds": bdoc.get("wall_seconds", 0),
                    "ops_completed": len(bops),
                    "points_completed": sum(len(v["tiers"]) for v in bops.values()),
                    "operations": bops,
                    "errors": {},
                    "note": f"committed baseline ({base_name})",
                }
            else:
                suite_data["engines"]["matlab_baseline"] = {
                    "wall_seconds": bdoc.get("wall_seconds", 0),
                    "ops_completed": len(bops),
                    "points_completed": sum(len(v["tiers"]) for v in bops.values()),
                    "operations": bops,
                    "errors": {},
                    "note": f"committed baseline ({base_name})",
                }

        out["suites"][suite_name] = suite_data

    return out
