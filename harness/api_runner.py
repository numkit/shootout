#!/usr/bin/env python3
"""
Pillar 2: Multi-Domain 5-Axis API Conformance Runner (10 domains, 50 modules, 10,404 probes).
Evaluates NumKit and RunMat against committed MATLAB R2025b snapshots.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
from collections import Counter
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

ALL_DOMAINS = (
    "core",
    "signal",
    "stats",
    "image",
    "comm",
    "control",
    "wavelet",
    "audio",
    "optim",
    "cas",
)

AXIS_NAMES = {
    "A": "Overloads & Dims",
    "B": "Flags, String & NV",
    "C": "Output Arities (nargout)",
    "D": "Type & Shape Polymorphism",
    "E": "Negative Error Parity",
}


@dataclass
class ProbeOutcome:
    key: str
    fn: str
    axis: str
    probe_id: str
    nout: int
    tol: float
    expect: str
    status: str  # ok | error | expected_error | undef_error | unexpected_ok | crash
    error_msg: str = ""
    vars: dict[str, dict[str, Any]] = field(default_factory=dict)


def _scan_matlab_line(line: str, bracket_depth: int, block_depth: int) -> tuple[int, int, bool]:
    n = len(line)
    i = 0
    has_cont = False
    block_openers = {"for", "parfor", "while", "if", "switch", "try"}

    while i < n:
        ch = line[i]
        if ch == "." and line[i:i + 3] == "...":
            has_cont = True
            break
        if ch == "%":
            break
        if ch == '"':
            i += 1
            while i < n:
                if line[i] == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            continue
        if ch == "'":
            prev_ch = line[i - 1] if i > 0 else ""
            is_transpose = bool(prev_ch and (prev_ch.isalnum() or prev_ch in "_)]}.'"))
            if is_transpose:
                i += 1
                continue
            i += 1
            while i < n:
                if line[i] == "'":
                    if i + 1 < n and line[i + 1] == "'":
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            continue
        if ch in "([{":
            bracket_depth += 1
            i += 1
        elif ch in ")]}":
            bracket_depth = max(0, bracket_depth - 1)
            i += 1
        elif ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (line[j].isalnum() or line[j] == "_"):
                j += 1
            tok = line[i:j]
            preceded_by_dot = i > 0 and line[i - 1] == "."
            if bracket_depth == 0 and not preceded_by_dot:
                if tok in block_openers:
                    block_depth += 1
                elif tok == "end":
                    block_depth = max(0, block_depth - 1)
            i = j
        else:
            i += 1

    return bracket_depth, block_depth, has_cont


def split_module_for_fallback(mod: Path) -> tuple[list[str], list[str], list[str]]:
    setup: list[str] = []
    probes: list[str] = []
    local_fns: list[str] = []

    lines = mod.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    in_local_fns = False
    cur_stmt: list[str] = []
    bracket_depth = 0
    block_depth = 0

    for line in lines:
        s = line.strip()
        if not in_local_fns and bracket_depth == 0 and block_depth == 0 and (
            s.startswith("function ") or s.startswith("function[")
        ):
            if cur_stmt:
                stmt_txt = "\n".join(cur_stmt)
                st_s = stmt_txt.lstrip()
                if st_s.startswith("nk_probe(") or st_s.startswith("nk_probe_err("):
                    probes.append(stmt_txt)
                else:
                    setup.append(stmt_txt)
                cur_stmt = []
            in_local_fns = True

        if in_local_fns:
            local_fns.append(line)
            continue

        if not cur_stmt and (not s or s.startswith("%")):
            continue

        cur_stmt.append(line)
        bracket_depth, block_depth, has_cont = _scan_matlab_line(line, bracket_depth, block_depth)
        if not has_cont and bracket_depth == 0 and block_depth == 0:
            stmt_txt = "\n".join(cur_stmt)
            st_s = stmt_txt.lstrip()
            if st_s.startswith("nk_probe(") or st_s.startswith("nk_probe_err("):
                probes.append(stmt_txt)
            else:
                setup.append(stmt_txt)
            cur_stmt = []

    if cur_stmt and not in_local_fns:
        stmt_txt = "\n".join(cur_stmt)
        st_s = stmt_txt.lstrip()
        if st_s.startswith("nk_probe(") or st_s.startswith("nk_probe_err("):
            probes.append(stmt_txt)
        else:
            setup.append(stmt_txt)

    return setup, probes, local_fns


def parse_probes_stdout(stdout: str) -> list[ProbeOutcome]:
    outcomes: list[ProbeOutcome] = []
    lines = stdout.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i].strip()
        if ln.startswith("__NKA_BEGIN__ "):
            parts = ln.split()
            key = parts[1]
            nout = int(parts[2])
            tol = float(parts[3])
            fn, axis, pid = (key.split("|", 2) + ["?", "?"])[:3]
            out = ProbeOutcome(
                key=key,
                fn=fn,
                axis=axis,
                probe_id=pid,
                nout=nout,
                tol=tol,
                expect="error" if axis == "E" else "ok",
                status="crash",
            )
            i += 1
            while i < n:
                cur = lines[i].strip()
                if cur == "__NKA_END__":
                    i += 1
                    break
                if cur.startswith("__VAR_BEGIN__ "):
                    vname, vdict, next_i = parse_var_stream(lines, i)
                    out.vars[vname] = vdict
                    i = next_i
                elif cur == "__NKA_OK__":
                    out.expect = "ok"
                    out.status = "ok"
                    i += 1
                elif cur.startswith("__NKA_ERR__ "):
                    out.expect = "ok"
                    out.status = "error"
                    out.error_msg = cur[len("__NKA_ERR__ "):]
                    i += 1
                elif cur.startswith("__NKA_EXPECTED_ERR__ "):
                    out.expect = "error"
                    out.status = "expected_error"
                    out.error_msg = cur[len("__NKA_EXPECTED_ERR__ "):]
                    i += 1
                elif cur.startswith("__NKA_UNDEF_ERR__ "):
                    out.expect = "error"
                    out.status = "undef_error"
                    out.error_msg = cur[len("__NKA_UNDEF_ERR__ "):]
                    i += 1
                elif cur == "__NKA_UNEXPECTED_OK__":
                    out.expect = "error"
                    out.status = "unexpected_ok"
                    i += 1
                else:
                    i += 1
            outcomes.append(out)
        else:
            i += 1
    return outcomes


def _stage_api_dir(td_path: Path, engine: str) -> None:
    for hname in ("nk_conf_dump_var.m", "nk_probe.m", "nk_probe_err.m", "nk_api_fixtures.m"):
        copy_m_clean(M_HELPERS_DIR / hname, td_path / hname)
    if engine.startswith("runmat"):
        write_runmat_toml(td_path, compat="matlab", gpu=False, source_roots=["."])


def _run_module_with_fallback(
    inv: EngineInventory,
    engine: str,
    mod_path: Path,
    expected_count: int,
) -> tuple[dict[str, ProbeOutcome], str]:
    """Run one API module, isolating any parse/compile errors down to individual probes."""
    recovered: dict[str, ProbeOutcome] = {}
    mod_err = ""

    with tempfile.TemporaryDirectory(prefix="nk_so_api_") as td:
        td_path = Path(td)
        _stage_api_dir(td_path, engine)
        script_path = td_path / mod_path.name
        copy_m_clean(mod_path, script_path)

        try:
            rc, stdout, stderr, _ = run_engine_script(inv, engine, script_path, td_path, timeout_s=60)
            got = parse_probes_stdout(stdout)
            for p in got:
                recovered[p.key] = p
            if rc == 0 and len(recovered) >= expected_count:
                return recovered, ""
            mod_err = (stderr or stdout).strip().splitlines()[-1] if (stderr or stdout).strip() else f"exit={rc}"
        except subprocess.TimeoutExpired:
            mod_err = "module timeout (60s)"
        finally:
            script_path.unlink(missing_ok=True)

        # Fallback: split setup + probes
        setup_stmts, probes, local_fns = split_module_for_fallback(mod_path)
        if not probes:
            return recovered, mod_err

        guarded_setup = [f"try\n{st}\ncatch\nend" for st in setup_stmts]

        def run_slice(active_setup: list[str], sub_probes: list[str], tag: str, tout: int = 25) -> tuple[list[ProbeOutcome], bool, str]:
            sp = td_path / f"slice_{tag}.m"
            body_parts = active_setup + sub_probes + ([""] + local_fns if local_fns else [])
            write_m_clean(sp, "\n".join(body_parts) + "\n")
            try:
                s_rc, s_out, s_err, _ = run_engine_script(inv, engine, sp, td_path, timeout_s=tout)
            except subprocess.TimeoutExpired:
                return [], False, "timeout"
            finally:
                sp.unlink(missing_ok=True)
            s_got = parse_probes_stdout(s_out)
            ok = (s_rc == 0) and (len(s_got) == len(sub_probes))
            err_tail = ((s_err or s_out).strip().splitlines() or [""])[-1][:240]
            return s_got, ok, err_tail

        # 1. Try all probes with guarded setup
        got_all, all_ok, _ = run_slice(guarded_setup, probes, "all_guarded", tout=45)
        for p in got_all:
            recovered[p.key] = p
        if all_ok:
            return recovered, ""

        # 2. Check if any setup statement itself failed to parse
        active_setup = guarded_setup
        if guarded_setup:
            _, setup_ok, _ = run_slice(guarded_setup, [], "setup_chk", tout=15)
            if not setup_ok:
                clean_setup: list[str] = []
                for si, gs in enumerate(guarded_setup):
                    _, st_ok, _ = run_slice([gs], [], f"setup_{si}", tout=10)
                    if st_ok:
                        clean_setup.append(gs)
                active_setup = clean_setup

        # 3. Also test if local_fns block fails to parse
        if local_fns:
            _, lf_ok, _ = run_slice(active_setup, [], "lf_chk", tout=15)
            if not lf_ok:
                local_fns = []

        # 4. Hierarchical chunk isolation (24 -> 6 -> 1)
        def run_chunk_recursive(sub: list[str], tag: str) -> None:
            if not sub:
                return
            got_c, ok_c, _ = run_slice(active_setup, sub, tag, tout=20 if len(sub) > 1 else 12)
            for p in got_c:
                recovered[p.key] = p
            if ok_c or len(sub) == 1:
                return
            step = 6 if len(sub) > 6 else 1
            for idx in range(0, len(sub), step):
                part = sub[idx:idx + step]
                run_chunk_recursive(part, f"{tag}_{idx}")

        for ci in range(0, len(probes), 24):
            run_chunk_recursive(probes[ci:ci + 24], f"c{ci}")

    return recovered, mod_err


def _verify_module(
    inv: EngineInventory,
    engine: str,
    domain: str,
    mod_path: Path,
    snap_path: Path,
) -> dict[str, Any]:
    snap_doc = json.loads(snap_path.read_text(encoding="utf-8"))
    snap_probes: dict[str, Any] = snap_doc.get("probes", {})
    t0 = time.perf_counter()
    got_map, mod_err = _run_module_with_fallback(inv, engine, mod_path, len(snap_probes))
    wall_s = round(time.perf_counter() - t0, 2)

    counts = {
        "total": len(snap_probes),
        "pass": 0,
        "value_mismatch": 0,
        "missing_fn": 0,
        "error": 0,
        "unexpected_ok": 0,
        "not_run": 0,
    }
    axis_pass: Counter[str] = Counter()
    axis_tot: Counter[str] = Counter()
    fn_pass: Counter[str] = Counter()
    fn_tot: Counter[str] = Counter()
    sample_failures: list[dict[str, str]] = []

    for key, exp in snap_probes.items():
        fn = exp["fn"]
        ax = exp["axis"]
        tol = float(exp.get("tol", 1e-11))
        expect = exp.get("expect", "ok")
        axis_tot[ax] += 1
        fn_tot[fn] += 1

        act = got_map.get(key)
        if act is None:
            counts["not_run"] += 1
            if len(sample_failures) < 12:
                sample_failures.append({"key": key, "reason": "not_run (compile/parse failure in chunk)"})
            continue

        if expect == "error":
            if act.status == "expected_error":
                counts["pass"] += 1
                axis_pass[ax] += 1
                fn_pass[fn] += 1
            elif act.status == "undef_error":
                counts["missing_fn"] += 1
                if len(sample_failures) < 12:
                    sample_failures.append({"key": key, "reason": f"missing_fn: {act.error_msg[:140]}"})
            elif act.status == "unexpected_ok":
                counts["unexpected_ok"] += 1
                if len(sample_failures) < 12:
                    sample_failures.append({"key": key, "reason": "unexpected_ok (did not error)"})
            else:
                counts["error"] += 1
                if len(sample_failures) < 12:
                    sample_failures.append({"key": key, "reason": f"{act.status}: {act.error_msg[:140]}"})
            continue

        # expect == "ok"
        if act.status != "ok":
            low_err = act.error_msg.lower()
            if "undefined function" in low_err or "unrecognized function" in low_err:
                counts["missing_fn"] += 1
            else:
                counts["error"] += 1
            if len(sample_failures) < 12:
                sample_failures.append({"key": key, "reason": f"{act.status}: {act.error_msg[:140]}"})
            continue

        errs: list[str] = []
        for vn, ev in exp.get("vars", {}).items():
            if vn not in act.vars:
                errs.append(f"missing {vn}")
                continue
            errs.extend(compare_var(vn, ev, act.vars[vn], tol))

        if errs:
            counts["value_mismatch"] += 1
            if len(sample_failures) < 12:
                sample_failures.append({"key": key, "reason": f"mismatch: {'; '.join(errs[:2])}"})
        else:
            counts["pass"] += 1
            axis_pass[ax] += 1
            fn_pass[fn] += 1

    full_fns = sum(1 for f, tot in fn_tot.items() if fn_pass[f] == tot)
    any_fns = sum(1 for f in fn_tot if fn_pass[f] > 0)

    return {
        "domain": domain,
        "module": mod_path.stem,
        "wall_seconds": wall_s,
        "mod_err": mod_err,
        "counts": counts,
        "full_fns": full_fns,
        "any_fns": any_fns,
        "total_fns": len(fn_tot),
        "axis_pass": dict(axis_pass),
        "axis_tot": dict(axis_tot),
        "sample_failures": sample_failures,
    }


def run_api_pillar(
    inv: EngineInventory,
    engines: list[str] | None = None,
    domains: list[str] | None = None,
    workers: int = 4,
) -> dict[str, Any]:
    if engines is None:
        engines = []
        if inv.numkit_exe:
            engines.append("numkit")
        if inv.runmat_exe:
            engines.append("runmat-cpu")
    if domains is None:
        domains = list(ALL_DOMAINS)

    tasks: list[tuple[str, Path, Path]] = []
    for dom in domains:
        sdir = inv.conformance_dir / "api" / "suites" / dom
        ndir = inv.conformance_dir / "api" / "snapshots" / dom
        if not sdir.is_dir():
            continue
        for mod_path in sorted(sdir.glob("*.m")):
            snap_path = ndir / f"{mod_path.stem}.json"
            if snap_path.is_file():
                tasks.append((dom, mod_path, snap_path))

    out: dict[str, Any] = {
        "schema_version": 1,
        "domains": domains,
        "module_count": len(tasks),
        "engines": {},
    }

    for eng in engines:
        print(f"[pillar2:api] Running {len(tasks)} API modules across {len(domains)} domains on {eng} (workers={workers})...", flush=True)
        t0 = time.perf_counter()
        mod_results: list[dict[str, Any]] = []
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futs = {
                pool.submit(_verify_module, inv, eng, dom, mp, sp): (dom, mp.stem)
                for dom, mp, sp in tasks
            }
            for fut in as_completed(futs):
                r = fut.result()
                mod_results.append(r)
                c = r["counts"]
                pct = 100.0 * c["pass"] / max(1, c["total"])
                print(
                    f"  [{eng}] {r['domain']}/{r['module']}: {c['pass']}/{c['total']} ({pct:.1f}%) "
                    f"fns={r['full_fns']}/{r['total_fns']} ({r['wall_seconds']}s)",
                    flush=True,
                )

        mod_results.sort(key=lambda r: (ALL_DOMAINS.index(r["domain"]) if r["domain"] in ALL_DOMAINS else 99, r["module"]))
        wall_s = round(time.perf_counter() - t0, 2)

        by_domain: dict[str, Any] = {}
        overall_counts = Counter()
        overall_ax_p = Counter()
        overall_ax_t = Counter()
        overall_full_fns = 0
        overall_any_fns = 0
        overall_tot_fns = 0

        for r in mod_results:
            dom = r["domain"]
            db = by_domain.setdefault(
                dom,
                {
                    "counts": Counter(),
                    "axis_pass": Counter(),
                    "axis_tot": Counter(),
                    "full_fns": 0,
                    "any_fns": 0,
                    "total_fns": 0,
                    "modules": [],
                },
            )
            for k, v in r["counts"].items():
                db["counts"][k] += v
                overall_counts[k] += v
            for ax, v in r["axis_pass"].items():
                db["axis_pass"][ax] += v
                overall_ax_p[ax] += v
            for ax, v in r["axis_tot"].items():
                db["axis_tot"][ax] += v
                overall_ax_t[ax] += v
            db["full_fns"] += r["full_fns"]
            db["any_fns"] += r["any_fns"]
            db["total_fns"] += r["total_fns"]
            overall_full_fns += r["full_fns"]
            overall_any_fns += r["any_fns"]
            overall_tot_fns += r["total_fns"]
            db["modules"].append(r)

        for db in by_domain.values():
            db["counts"] = dict(db["counts"])
            db["axis_pass"] = dict(db["axis_pass"])
            db["axis_tot"] = dict(db["axis_tot"])

        tot_p = overall_counts["pass"]
        tot_n = overall_counts["total"]
        print(
            f"[pillar2:api] {eng} TOTAL: {tot_p}/{tot_n} ({100.0 * tot_p / max(1, tot_n):.1f}%), "
            f"full_fns={overall_full_fns}/{overall_tot_fns}, wall={wall_s}s",
            flush=True,
        )
        out["engines"][eng] = {
            "wall_seconds": wall_s,
            "totals": {
                "counts": dict(overall_counts),
                "full_fns": overall_full_fns,
                "any_fns": overall_any_fns,
                "total_fns": overall_tot_fns,
                "axis_pass": dict(overall_ax_p),
                "axis_tot": dict(overall_ax_t),
            },
            "by_domain": by_domain,
        }

    return out
