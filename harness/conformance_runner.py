#!/usr/bin/env python3
"""
Pillar 1: Language, VM, OOP, Numerical & Workflow Conformance Runner (168 cases).
Compares NumKit and RunMat against committed MATLAB R2025b ground-truth snapshots.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .compare import compare_var, parse_var_stream
from .engines import (
    EngineInventory,
    copy_m_clean,
    run_engine_script,
    write_m_clean,
    write_runmat_toml,
)

M_HELPERS_DIR = Path(__file__).resolve().parent / "m_helpers"
DEFAULT_TOL = 1e-11


@dataclass
class CaseSpec:
    case_id: str
    suite: str
    name: str
    entry: Path
    case_dir: Path | None
    expect: str = "ok"
    tol: float = DEFAULT_TOL
    bench: bool = False
    tags: list[str] = field(default_factory=list)


def parse_directives(path: Path) -> dict[str, str]:
    info: dict[str, str] = {}
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        if not s.startswith("%"):
            break
        m = re.match(r"^%\s*@([a-zA-Z0-9_-]+)\s*:\s*(.+)$", s)
        if m:
            info[m.group(1).lower()] = m.group(2).strip()
    return info


def discover_cases(conf_dir: Path, suite_filter: str | None = None) -> list[CaseSpec]:
    suite_root = conf_dir / "suite"
    cases: list[CaseSpec] = []
    for suite_dir in sorted(p for p in suite_root.iterdir() if p.is_dir()):
        suite_name = suite_dir.name
        if suite_filter and suite_filter not in suite_name:
            continue
        entries: list[tuple[str, Path, Path | None]] = []
        for item in sorted(suite_dir.iterdir()):
            if item.is_file() and item.suffix == ".m":
                entries.append((item.stem, item, None))
            elif item.is_dir() and item.name == "negative":
                for neg in sorted(item.glob("*.m")):
                    entries.append((f"negative/{neg.stem}", neg, None))
            elif item.is_dir() and (item / "main.m").is_file():
                entries.append((item.name, item / "main.m", item))
        for rel_name, entry_path, folder_dir in entries:
            case_id = f"{suite_name}/{rel_name}"
            meta = parse_directives(entry_path)
            default_expect = "parse-error" if rel_name.startswith("negative/") else "ok"
            expect = meta.get("expect", default_expect).lower()
            tol = float(meta.get("tol", str(DEFAULT_TOL)))
            bench = meta.get("bench", "false").lower() in ("true", "1", "yes")
            tags = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
            cases.append(
                CaseSpec(
                    case_id=case_id,
                    suite=suite_name,
                    name=rel_name,
                    entry=entry_path,
                    case_dir=folder_dir,
                    expect=expect,
                    tol=tol,
                    bench=bench,
                    tags=tags,
                )
            )
    return cases


def load_snapshots(conf_dir: Path) -> dict[str, dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for p in sorted((conf_dir / "snapshots").glob("*.json")):
        doc = json.loads(p.read_text(encoding="utf-8"))
        for cid, entry in doc.get("cases", {}).items():
            merged[cid] = entry
    return merged


def _top_level_out_vars(snap_vars: dict[str, Any]) -> list[str]:
    names: list[str] = []
    for k in snap_vars.keys():
        if k.startswith("out_") and "{" not in k and "." not in k and "(" not in k:
            names.append(k)
    return sorted(set(names))


def _inject_epilogue_before_local_fns(source: str, epilogue_lines: list[str]) -> str:
    """Insert epilogue right before the first top-level `function` definition in a script."""
    lines = source.splitlines()
    insert_at = len(lines)
    in_block_comment = False
    for idx, line in enumerate(lines):
        s = line.strip()
        if s.startswith("%{"):
            in_block_comment = True
            continue
        if in_block_comment:
            if s.startswith("%}"):
                in_block_comment = False
            continue
        if not s or s.startswith("%"):
            continue
        if re.match(r"^function\b", s):
            insert_at = idx
            break
    merged = lines[:insert_at] + [""] + epilogue_lines + [""] + lines[insert_at:]
    return "\n".join(merged) + "\n"


def _copy_case_tree(src_dir: Path, dst_dir: Path) -> None:
    for item in src_dir.rglob("*"):
        rel = item.relative_to(src_dir)
        target = dst_dir / rel
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        elif item.suffix.lower() == ".m":
            copy_m_clean(item, target)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)


def _classify_error_kind(msg: str) -> str:
    low = msg.lower()
    if any(
        tok in low
        for tok in (
            "syntaxerror",
            "syntax error",
            "parse error",
            "parse:",
            "unexpected token",
            "invalid token",
            "unterminated",
            "expected 'end'",
            "illegal use of reserved",
            "runmat:syntaxerror",
            "cannot appear after",
        )
    ):
        return "parse-error"
    return "runtime-error"


def _run_single_case(
    inv: EngineInventory,
    engine: str,
    case: CaseSpec,
    snap: dict[str, Any] | None,
    timeout_s: int = 30,
) -> dict[str, Any]:
    gpu = engine == "runmat-gpu"
    with tempfile.TemporaryDirectory(prefix="nk_so_c_") as td:
        td_path = Path(td)
        copy_m_clean(M_HELPERS_DIR / "nk_conf_dump_var.m", td_path / "nk_conf_dump_var.m")
        copy_m_clean(M_HELPERS_DIR / "nk_conf_timer.m", td_path / "nk_conf_timer.m")
        if engine.startswith("runmat"):
            write_runmat_toml(td_path, compat="matlab", gpu=gpu, source_roots=["."])

        if case.case_dir is not None:
            _copy_case_tree(case.case_dir, td_path)
            entry_in_td = td_path / "main.m"
        else:
            entry_in_td = td_path / case.entry.name
            copy_m_clean(case.entry, entry_in_td)

        expected_vars = snap.get("vars", {}) if snap else {}
        top_vars = _top_level_out_vars(expected_vars)

        if case.expect == "ok":
            src = entry_in_td.read_text(encoding="utf-8-sig", errors="replace")
            epilogue = ["fprintf('__SO_DONE__\\n');"]
            if top_vars:
                for vn in top_vars:
                    epilogue.append(f"try; nk_conf_dump_var('{vn}', {vn}, 0); catch; end")
            else:
                epilogue.extend([
                    "vars__ = sort(who('out_*'));",
                    "for k__ = 1:numel(vars__)",
                    "    try; nk_conf_dump_var(vars__{k__}, eval(vars__{k__}), 0); catch; end",
                    "end",
                ])
            epilogue.append("fprintf('__SO_VARS_OK__\\n');")
            wrapped = _inject_epilogue_before_local_fns(src, epilogue)
            write_m_clean(entry_in_td, wrapped)

        try:
            rc, stdout, stderr, wall_ms = run_engine_script(
                inv, engine, entry_in_td, td_path, timeout_s=timeout_s
            )
        except subprocess.TimeoutExpired:
            return {
                "case_id": case.case_id,
                "suite": case.suite,
                "expect": case.expect,
                "status": "timeout",
                "category": "timeout_or_crash",
                "wall_ms": round(timeout_s * 1000.0, 1),
                "detail": f"timeout after {timeout_s}s",
            }

        combined = (stderr or "") + "\n" + (stdout or "")
        tail_err = " | ".join(ln.strip() for ln in combined.strip().splitlines()[-4:] if ln.strip())[:400]

        if case.expect == "parse-error":
            if rc != 0:
                return {
                    "case_id": case.case_id,
                    "suite": case.suite,
                    "expect": case.expect,
                    "status": "pass",
                    "category": "pass",
                    "wall_ms": round(wall_ms, 2),
                    "detail": tail_err,
                }
            return {
                "case_id": case.case_id,
                "suite": case.suite,
                "expect": case.expect,
                "status": "fail",
                "category": "syntax_or_compile_error",
                "wall_ms": round(wall_ms, 2),
                "detail": "expected parse-error, but engine exited 0",
            }

        if case.expect == "runtime-error":
            if rc != 0:
                return {
                    "case_id": case.case_id,
                    "suite": case.suite,
                    "expect": case.expect,
                    "status": "pass",
                    "category": "pass",
                    "wall_ms": round(wall_ms, 2),
                    "detail": tail_err,
                }
            return {
                "case_id": case.case_id,
                "suite": case.suite,
                "expect": case.expect,
                "status": "fail",
                "category": "mismatch",
                "wall_ms": round(wall_ms, 2),
                "detail": "expected runtime-error, but engine exited 0",
            }

        # Positive case
        if rc != 0 or "__SO_VARS_OK__" not in stdout:
            err_cat = "syntax_or_compile_error" if _classify_error_kind(combined) == "parse-error" else "runtime_error"
            return {
                "case_id": case.case_id,
                "suite": case.suite,
                "expect": case.expect,
                "status": "fail",
                "category": err_cat,
                "wall_ms": round(wall_ms, 2),
                "detail": tail_err or f"exit={rc}",
            }

        lines = stdout.splitlines()
        actual_vars: dict[str, dict[str, Any]] = {}
        i = 0
        while i < len(lines):
            if lines[i].strip().startswith("__VAR_BEGIN__ "):
                vn, vd, next_i = parse_var_stream(lines, i)
                actual_vars[vn] = vd
                i = next_i
            else:
                i += 1

        if not snap:
            return {
                "case_id": case.case_id,
                "suite": case.suite,
                "expect": case.expect,
                "status": "fail",
                "category": "runtime_error",
                "wall_ms": round(wall_ms, 2),
                "detail": "missing reference snapshot",
            }

        errs: list[str] = []
        for vn, ev in expected_vars.items():
            if vn not in actual_vars:
                errs.append(f"missing var '{vn}'")
                continue
            errs.extend(compare_var(vn, ev, actual_vars[vn], case.tol))

        if errs:
            return {
                "case_id": case.case_id,
                "suite": case.suite,
                "expect": case.expect,
                "status": "fail",
                "category": "mismatch",
                "wall_ms": round(wall_ms, 2),
                "detail": "; ".join(errs[:4]),
            }

        return {
            "case_id": case.case_id,
            "suite": case.suite,
            "expect": case.expect,
            "status": "pass",
            "category": "pass",
            "wall_ms": round(wall_ms, 2),
            "detail": "",
        }


def run_conformance_pillar(
    inv: EngineInventory,
    engines: list[str] | None = None,
    suite_filter: str | None = None,
    workers: int = 4,
) -> dict[str, Any]:
    cases = discover_cases(inv.conformance_dir, suite_filter=suite_filter)
    snapshots = load_snapshots(inv.conformance_dir)

    if engines is None:
        engines = []
        if inv.numkit_exe:
            engines.append("numkit")
        if inv.runmat_exe:
            engines.append("runmat-cpu")

    out: dict[str, Any] = {
        "schema_version": 1,
        "total_cases": len(cases),
        "suites": sorted({c.suite for c in cases}),
        "engines": {},
    }

    for eng in engines:
        target_cases = cases
        if eng == "runmat-gpu":
            target_cases = [c for c in cases if c.suite in ("06_linalg_num", "07_kernels", "10_core_workflows")]

        print(f"[pillar1:conformance] Running {len(target_cases)} case(s) on {eng} (workers={workers})...", flush=True)
        t0 = time.perf_counter()
        results: list[dict[str, Any]] = []
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futs = {
                pool.submit(_run_single_case, inv, eng, c, snapshots.get(c.case_id)): c
                for c in target_cases
            }
            for fut in as_completed(futs):
                results.append(fut.result())

        results.sort(key=lambda r: r["case_id"])
        wall_s = round(time.perf_counter() - t0, 2)

        by_suite: dict[str, dict[str, int]] = {}
        totals = {"total": len(results), "pass": 0, "mismatch": 0, "syntax_or_compile_error": 0, "runtime_error": 0, "timeout_or_crash": 0}
        for r in results:
            cat = r["category"]
            totals[cat] = totals.get(cat, 0) + 1
            sb = by_suite.setdefault(r["suite"], {"total": 0, "pass": 0, "mismatch": 0, "syntax_or_compile_error": 0, "runtime_error": 0, "timeout_or_crash": 0})
            sb["total"] += 1
            sb[cat] = sb.get(cat, 0) + 1

        pct = 100.0 * totals["pass"] / max(1, totals["total"])
        print(
            f"[pillar1:conformance] {eng}: {totals['pass']}/{totals['total']} ({pct:.1f}%) "
            f"[mismatch={totals['mismatch']}, syntax={totals['syntax_or_compile_error']}, "
            f"runtime={totals['runtime_error']}, timeout={totals['timeout_or_crash']}] in {wall_s}s",
            flush=True,
        )
        out["engines"][eng] = {
            "wall_seconds": wall_s,
            "totals": totals,
            "by_suite": by_suite,
            "cases": results,
        }

    return out
