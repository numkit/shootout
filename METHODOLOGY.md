# Shootout Methodology & Configuration

This repository provides a clean-room (`0BSD`), reproducible test and benchmark suite comparing MATLAB-language runtimes against committed **MATLAB R2025b** ground-truth snapshots from [`numkit/conformance`](https://github.com/numkit/conformance) (mounted at `external/conformance`).

---

## 1. Core MATLAB vs. Domain Toolboxes

A key methodological principle of this suite is separating **Core MATLAB language/library behavior** from domain toolboxes:

- **Core MATLAB (`conformance/` + `api/core`):**
  - `conformance` covers **174** end-to-end language, syntax, indexing, type, OOP (`classdef`), linear algebra, loop kernel, file I/O, and workflow scenarios: suites `01`–`08` + `10_core_workflows` (**156 cases**) strictly use Core MATLAB with zero domain toolboxes, while `09_workflows/` (**18 cases**) exercises cross-toolbox pipelines.
  - `api` domain `core` tests 4,486 isolated 5-axis probes across 756 Core MATLAB functions.
- **9 Domain Toolboxes (`api/signal, stats, image, comm, control, wavelet, audio, optim, cas`):**
  - 5,918 probes across 1,060 toolbox functions. RunMat does **not** claim full MATLAB toolbox coverage, so scoreboard tables report **Core MATLAB** (`156` conformance cases, `4,486` API probes) separately from the **10-domain / toolbox-inclusive totals** (`174` conformance cases, `10,404` API probes).

The standalone `repros/` directory (15 scripts) strictly restricts itself to **Core MATLAB R2025b** (syntax, parser/compiler diagnostics, VM scoping/`onCleanup`, `classdef`, scalar/stencil loops, dense linalg/FFT, pure-`single` GPU/CPU fusion, and `runmat compile`) — zero toolbox functions are used in `repros/`.

---

## 2. Exact RunMat Configuration

Every RunMat CPU and GPU invocation is pinned to an explicit, isolated `runmat.toml` with MATLAB compatibility and full optimization enabled (`RUNMAT_CONFIG`, `RUNMAT_AOT_CACHE_DIR`, `RUNMAT_USER_SETTINGS`).

### `runmat-cpu` (`repros/runmat_cpu.toml`)

```toml
[package]
name = "shootout-repro-cpu"
version = "0.1.0"

[sources]
roots = ["."]

[runtime.language]
compat = "matlab"

[runtime.jit]
enabled = true
optimization_level = "speed"

[runtime.accelerate]
enabled = false
provider = "inprocess"
allow_inprocess_fallback = true
wgpu_power_preference = "high-performance"

[runtime.plotting]
mode = "headless"
force_headless = true
```

### `runmat-gpu` (`repros/runmat_gpu.toml`)

Identical to `runmat_cpu.toml`, except `[runtime.accelerate]` sets:

```toml
[runtime.accelerate]
enabled = true
provider = "wgpu"
allow_inprocess_fallback = true
wgpu_power_preference = "high-performance"
```

---

## 3. Ground Truth & Tolerance Rules

- **Ground truth:** JSON snapshots in `external/conformance/snapshots/` and `external/conformance/api/snapshots/` generated on **MATLAB R2025b** (`nk_snap.m` / `nk_api_run.m`). Anyone with a local MATLAB installation can regenerate and verify these snapshots directly from the suite `.m` files.
- **Tolerances:** Strict analytical equality or `1e-11`–`1e-5` depending on precision (`double` vs `single` / iterative solvers), matching the probe tolerance metadata in the conformance suite.
- **Known NumKit divergences:** Across `10,404` API probes, NumKit passes `10,340` (`99.4%`, `error=0`), with `64` documented value/complex-flag mismatches (e.g. ULP rounding in `single` `cos`, quadruple-root numerical differences in `butter(4, 0.25)`, exact real roots narrowing `+0i`). Full failure diagnostics appear in [`reports/`](reports/).

---

## 4. Benchmark Timing, Memory Footprint & Timeouts

- **Warm-up:** Every microbenchmark, XL workload (25 measurement points across `xl01`–`xl09`, including zero-`double` pure-`f32` `xl08_stencil2d_f32` and `xl09_mlp_forward_f32`), and AOT kernel performs an untimed warm-up invocation before collecting `tic`/`toc` timing samples (3–5 trials, reporting median and min).
- **AOT pure-compute isolation:** `aot_runner.py` compiles both a `1x` executable and a `Nx` looped wrapper to subtract OS `CreateProcess`/`exec` spawn overhead from native binary runtime.
- **Pillar 6 Startup & Peak Memory (RSS) Footprint:** `footprint_runner.py` executes 4 standardized scripts (`cli_startup`, `jit_loop_rss`, `tensor_f32_20m`, `linalg_lu_1024`) as fresh OS child processes, recording cold first-run wall latency, warm process-invocation median latency, and OS-level Peak Working Set / RSS across the entire child process tree (capturing worker subprocesses such as `MATLAB.exe` under `matlab -batch`).
- **Timeouts:**
  - Microbenchmark scripts: `120s` per suite/tier (`core_perf` / `toolbox_perf`).
  - AOT kernels (`runmat-cpu` / `runmat compile`): `90s` per kernel.
  - XL workloads: `90s` per sub-tier, `120s` per file.
  - Footprint runs: `60s` per invocation.
  - Standalone `repros/run_repros.py`: `60s` per script (`--timeout N` configurable).
- **Openness to fixes & PRs:** PRs tuning RunMat CLI flags/`runmat.toml` options or contributing new neutral workloads are welcome.
