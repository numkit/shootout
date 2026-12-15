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
from harness.microbench_runner import run_microbench_pillar
from harness.report_gen import generate_all_reports
from harness.xl_runner import run_xl_pillar

RESULTS_DIR = SHOOTOUT_ROOT / "results"
REPORTS_DIR = SHOOTOUT_ROOT / "reports"


def _save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"[shootout] Saved {path.relative_to(SHOOTOUT_ROOT)}", flush=True)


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
        choices=["all", "env", "conformance", "api", "microbench", "aot", "xl", "report"],
        help="Which pillar(s) to execute",
    )
    ap.add_argument("--no-matlab", action="store_true", help="Skip live MATLAB execution")
    ap.add_argument("--workers", type=int, default=4, help="Parallel workers for correctness suites (default: 4)")
    ap.add_argument("--suite-filter", default=None, help="Filter conformance suite name")
    ap.add_argument("--domains", default=None, help="Comma-separated API domains (default: all 10)")
    ap.add_argument("--numkit-exe", default=None)
    ap.add_argument("--runmat-exe", default=None)
    ap.add_argument("--matlab-exe", default=None)
    ap.add_argument("--conformance-dir", default=None)
    args = ap.parse_args()

    inv = discover_engines(
        numkit_arg=args.numkit_exe,
        runmat_arg=args.runmat_exe,
        matlab_arg=args.matlab_exe,
        conformance_arg=args.conformance_dir,
    )
    if args.no_matlab:
        inv.matlab_exe = None

    if args.command in ("all", "env"):
        env_info = collect_environment_info(inv)
        _save_json(RESULTS_DIR / "environment.json", env_info)

    if args.command in ("all", "conformance"):
        c_engines = [e for e, ok in [("numkit", inv.numkit_exe), ("runmat-cpu", inv.runmat_exe), ("runmat-gpu", inv.runmat_exe)] if ok]
        res = run_conformance_pillar(inv, engines=c_engines, suite_filter=args.suite_filter, workers=args.workers)
        _save_json(RESULTS_DIR / "01_conformance.json", res)

    if args.command in ("all", "api"):
        doms = [d.strip() for d in args.domains.split(",")] if args.domains else list(ALL_DOMAINS)
        a_engines = [e for e, ok in [("numkit", inv.numkit_exe), ("runmat-cpu", inv.runmat_exe)] if ok]
        res = run_api_pillar(inv, engines=a_engines, domains=doms, workers=args.workers)
        _save_json(RESULTS_DIR / "02_api_parity.json", res)

    if args.command in ("all", "microbench"):
        m_engines = [
            e for e, ok in [
                ("numkit", inv.numkit_exe),
                ("runmat-cpu", inv.runmat_exe),
                ("matlab", inv.matlab_exe),
            ] if ok
        ]
        res = run_microbench_pillar(inv, engines=m_engines, suites=["core", "toolboxes"])
        _save_json(RESULTS_DIR / "03_microbenchmarks.json", res)

    if args.command in ("all", "aot"):
        k_engines = []
        if inv.numkit_exe:
            k_engines.extend(["numkit", "numkit-aot"])
        if inv.runmat_exe:
            k_engines.extend(["runmat-cpu", "runmat-aot"])
        if inv.matlab_exe:
            k_engines.append("matlab")
        res = run_aot_pillar(inv, engines=k_engines)
        _save_json(RESULTS_DIR / "04_aot_kernels.json", res)

    if args.command in ("all", "xl"):
        x_engines = [
            e for e, ok in [
                ("numkit", inv.numkit_exe),
                ("runmat-cpu", inv.runmat_exe),
                ("runmat-gpu", inv.runmat_exe),
                ("matlab", inv.matlab_exe),
            ] if ok
        ]
        res = run_xl_pillar(inv, engines=x_engines)
        _save_json(RESULTS_DIR / "05_xl_workloads.json", res)

    if args.command in ("all", "report"):
        generate_all_reports(RESULTS_DIR, REPORTS_DIR, SHOOTOUT_ROOT / "README.md")
        print("[shootout] Generated reports/ and README.md", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
