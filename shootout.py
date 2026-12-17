#!/usr/bin/env python3
"""
Unified CLI for the NumKit vs RunMat Shootout benchmark & conformance suite.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from harness.aot_runner import run_aot_pillar
from harness.api_runner import ALL_DOMAINS, run_api_pillar
from harness.conformance_runner import run_conformance_pillar
from harness.engines import (
    SHOOTOUT_ROOT,
    collect_environment_info,
    discover_engines,
)
from harness.footprint_runner import run_footprint_pillar
from harness.microbench_runner import run_microbench_pillar
from harness.report_gen import generate_all_reports
from harness.xl_runner import run_xl_pillar

RESULTS_DIR = SHOOTOUT_ROOT / "results"
REPORTS_DIR = SHOOTOUT_ROOT / "reports"


def _merge_json(path: Path, new_data: dict, kind: str) -> dict:
    if not path.is_file():
        return new_data
    try:
        old_data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return new_data
    if not isinstance(old_data, dict):
        return new_data

    merged = dict(old_data)
    if kind == "env":
        for k in ("schema_version", "recorded_utc", "os", "hardware"):
            if k in new_data:
                merged[k] = new_data[k]
        old_eng = dict(old_data.get("engines", {}))
        old_eng.update(new_data.get("engines", {}))
        merged["engines"] = old_eng
    elif kind == "conformance":
        for k, v in new_data.items():
            if k != "engines":
                merged[k] = v
        old_eng = dict(old_data.get("engines", {}))
        old_eng.update(new_data.get("engines", {}))
        merged["engines"] = old_eng
    elif kind == "api":
        for k, v in new_data.items():
            if k != "engines":
                merged[k] = v
        old_eng = dict(old_data.get("engines", {}))
        old_eng.update(new_data.get("engines", {}))
        merged["engines"] = old_eng
    elif kind == "xl":
        merged["schema_version"] = new_data.get("schema_version", merged.get("schema_version", 1))
        old_wl = list(old_data.get("workloads", []))
        for w in new_data.get("workloads", []):
            if w not in old_wl:
                old_wl.append(w)
        merged["workloads"] = sorted(old_wl)
        old_eng = {k: dict(v) for k, v in old_data.get("engines", {}).items()}
        for eng, ed in new_data.get("engines", {}).items():
            prev = dict(old_eng.get(eng, {}))
            prev_rows = dict(prev.get("rows", {}))
            prev_rows.update(ed.get("rows", {}))
            prev_errs = dict(prev.get("errors", {}))
            prev_errs.update(ed.get("errors", {}))
            old_eng[eng] = {
                "wall_seconds": round(prev.get("wall_seconds", 0.0) + ed.get("wall_seconds", 0.0), 2),
                "points_completed": len(prev_rows),
                "rows": prev_rows,
                "errors": prev_errs,
            }
        merged["engines"] = old_eng
    elif kind == "footprint":
        merged["schema_version"] = new_data.get("schema_version", merged.get("schema_version", 1))
        if "workloads" in new_data:
            merged["workloads"] = new_data["workloads"]
        old_dist = dict(old_data.get("distribution", {}))
        old_dist.update(new_data.get("distribution", {}))
        merged["distribution"] = old_dist
        old_eng = dict(old_data.get("engines", {}))
        old_eng.update(new_data.get("engines", {}))
        merged["engines"] = old_eng
    elif kind == "microbench":
        merged["schema_version"] = new_data.get("schema_version", merged.get("schema_version", 1))
        old_suites = dict(old_data.get("suites", {}))
        for sname, sdata in new_data.get("suites", {}).items():
            prev_s = dict(old_suites.get(sname, {}))
            prev_eng = dict(prev_s.get("engines", {}))
            prev_eng.update(sdata.get("engines", {}))
            merged_s = dict(prev_s)
            for sk, sv in sdata.items():
                if sk != "engines":
                    merged_s[sk] = sv
            merged_s["engines"] = prev_eng
            old_suites[sname] = merged_s
        merged["suites"] = old_suites
    elif kind == "aot":
        for k in ("schema_version", "kernels"):
            if k in new_data:
                merged[k] = new_data[k]
        old_res = {k: dict(v) for k, v in old_data.get("results", {}).items()}
        for kname, kres in new_data.get("results", {}).items():
            cur = old_res.setdefault(kname, {})
            cur.update(kres)
        merged["results"] = old_res
    return merged


def _save_json(path: Path, data: dict, merge: bool = False, kind: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    out = _merge_json(path, data, kind) if merge and kind else data
    path.write_text(json.dumps(out, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    tag = "Merged & saved" if merge else "Saved"
    print(f"[shootout] {tag} {path.relative_to(SHOOTOUT_ROOT)}", flush=True)


def main() -> int:
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    ap = argparse.ArgumentParser(description="NumKit vs RunMat Shootout Runner")
    ap.add_argument(
        "command",
        choices=["all", "env", "conformance", "api", "microbench", "aot", "xl", "footprint", "repro", "report"],
        help="Which pillar(s) to execute",
    )
    ap.add_argument("--no-matlab", action="store_true", help="Skip live MATLAB execution")
    ap.add_argument("--engines", default=None, help="Comma-separated engines to execute (e.g. numkit,numkit-aot)")
    ap.add_argument("--merge", action="store_true", help="Merge executed engine results into existing results/*.json")
    ap.add_argument("--workers", type=int, default=4, help="Parallel workers for correctness suites (default: 4)")
    ap.add_argument("--suite-filter", default=None, help="Filter conformance suite name")
    ap.add_argument("--domains", default=None, help="Comma-separated API domains (default: all 10)")
    ap.add_argument("--xl-filter", default=None, help="Comma-separated XL workload name filter (e.g. xl08,xl09)")
    ap.add_argument("--numkit-exe", default=None)
    ap.add_argument("--runmat-exe", default=None)
    ap.add_argument("--matlab-exe", default=None)
    ap.add_argument("--conformance-dir", default=None)
    args = ap.parse_args()

    need_conf = args.command in ("all", "conformance", "api", "microbench")
    inv = discover_engines(
        numkit_arg=args.numkit_exe,
        runmat_arg=args.runmat_exe,
        matlab_arg=args.matlab_exe,
        conformance_arg=args.conformance_dir,
        require_conformance=need_conf,
    )
    if args.no_matlab:
        inv.matlab_exe = None

    wanted: set[str] | None = None
    if args.engines:
        wanted = {e.strip() for e in args.engines.split(",") if e.strip()}

    def _filter_engines(default_list: list[str], aot_mode: bool = False) -> list[str]:
        if wanted is None:
            return default_list
        eff = set(wanted)
        if aot_mode and "numkit" in eff:
            eff.add("numkit-aot")
        return [e for e in default_list if e in eff]

    if args.command in ("all", "env"):
        env_info = collect_environment_info(inv)
        if wanted is not None:
            keep = set()
            if any(e.startswith("numkit") for e in wanted):
                keep.update({"numkit", "numkit_codegen"})
            if any(e.startswith("runmat") for e in wanted):
                keep.add("runmat")
            if "matlab" in wanted:
                keep.add("matlab")
            env_info["engines"] = {k: v for k, v in env_info.get("engines", {}).items() if k in keep}
        _save_json(RESULTS_DIR / "environment.json", env_info, merge=args.merge, kind="env")

    if args.command in ("all", "conformance"):
        c_engines = _filter_engines(
            [e for e, ok in [("numkit", inv.numkit_exe), ("runmat-cpu", inv.runmat_exe), ("runmat-gpu", inv.runmat_exe)] if ok]
        )
        if c_engines:
            res = run_conformance_pillar(inv, engines=c_engines, suite_filter=args.suite_filter, workers=args.workers)
            _save_json(RESULTS_DIR / "01_conformance.json", res, merge=args.merge, kind="conformance")

    if args.command in ("all", "api"):
        doms = [d.strip() for d in args.domains.split(",")] if args.domains else list(ALL_DOMAINS)
        a_engines = _filter_engines(
            [e for e, ok in [("numkit", inv.numkit_exe), ("runmat-cpu", inv.runmat_exe)] if ok]
        )
        if a_engines:
            res = run_api_pillar(inv, engines=a_engines, domains=doms, workers=args.workers)
            _save_json(RESULTS_DIR / "02_api_parity.json", res, merge=args.merge, kind="api")

    if args.command in ("all", "microbench"):
        m_engines = _filter_engines([
            e for e, ok in [
                ("numkit", inv.numkit_exe),
                ("runmat-cpu", inv.runmat_exe),
                ("matlab", inv.matlab_exe),
            ] if ok
        ])
        if m_engines:
            res = run_microbench_pillar(inv, engines=m_engines, suites=["core", "toolboxes"])
            _save_json(RESULTS_DIR / "03_microbenchmarks.json", res, merge=args.merge, kind="microbench")

    if args.command in ("all", "aot"):
        k_engines = []
        if inv.numkit_exe:
            k_engines.extend(["numkit", "numkit-aot"])
        if inv.runmat_exe:
            k_engines.extend(["runmat-cpu", "runmat-aot"])
        if inv.matlab_exe:
            k_engines.append("matlab")
        k_engines = _filter_engines(k_engines, aot_mode=True)
        if k_engines:
            res = run_aot_pillar(inv, engines=k_engines)
            _save_json(RESULTS_DIR / "04_aot_kernels.json", res, merge=args.merge, kind="aot")

    if args.command in ("all", "xl"):
        x_engines = _filter_engines([
            e for e, ok in [
                ("numkit", inv.numkit_exe),
                ("runmat-cpu", inv.runmat_exe),
                ("runmat-gpu", inv.runmat_exe),
                ("matlab", inv.matlab_exe),
            ] if ok
        ])
        if x_engines:
            res = run_xl_pillar(inv, engines=x_engines, xl_filter=args.xl_filter)
            _save_json(RESULTS_DIR / "05_xl_workloads.json", res, merge=args.merge, kind="xl")

    if args.command in ("all", "footprint"):
        f_engines = _filter_engines([
            e for e, ok in [
                ("numkit", inv.numkit_exe),
                ("numkit-aot", inv.numkit_exe),
                ("runmat-cpu", inv.runmat_exe),
                ("runmat-gpu", inv.runmat_exe),
                ("matlab", inv.matlab_exe),
            ] if ok
        ], aot_mode=True)
        if f_engines:
            res = run_footprint_pillar(inv, engines=f_engines)
            _save_json(RESULTS_DIR / "06_footprint.json", res, merge=args.merge, kind="footprint")

    if args.command == "repro":
        from repros.run_repros import run_all_repros
        return run_all_repros(
            runmat_exe=inv.runmat_exe,
            numkit_exe=inv.numkit_exe if (wanted is None or "numkit" in wanted) else None,
        )

    if args.command in ("all", "report"):
        generate_all_reports(RESULTS_DIR, REPORTS_DIR, SHOOTOUT_ROOT / "README.md")
        print("[shootout] Generated reports/ and README.md", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
