# Shootout Methodology & Configuration

This repository provides a clean-room (`0BSD`), reproducible test and benchmark suite comparing MATLAB-language runtimes against committed **MATLAB R2025b** ground-truth snapshots from [`numkit/conformance`](https://github.com/numkit/conformance) (mounted at `external/conformance`).

---

## 1. Core MATLAB vs. Domain Toolboxes

A key methodological principle of this suite is separating **Core MATLAB language/library behavior** from domain toolboxes:

- **Core MATLAB (`conformance/` + `api/core`):**
  - `conformance` covers 168 end-to-end language, syntax, indexing, type, OOP (`classdef`), linear algebra, loop kernel, file I/O, and workflow scenarios. Note: `09_workflows/` (18 cases) exercises cross-toolbox pipelines; suites `01`–`08` (150 cases) test Core MATLAB.
  - `api` domain `core` tests 4,486 isolated 5-axis probes across 756 Core MATLAB functions.
- **9 Domain Toolboxes (`api/signal, stats, image, comm, control, wavelet, audio, optim, cas`):**
  - 5,918 probes across 1,060 toolbox functions. RunMat does **not** claim full MATLAB toolbox coverage, so scoreboard tables report **Core MATLAB** (`4,486` probes) separately from the **10-domain total** (`10,404` probes).

The standalone `repros/` directory strictly restricts itself to **Core MATLAB R2025b** (syntax, `classdef`, scalar/stencil loops, dense linalg/FFT, elementwise fusion, and `runmat compile`) — zero toolbox functions are used in `repros/`.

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

## 4. Benchmark Timing & Timeouts

- **Warm-up:** Every microbenchmark, XL workload, and AOT kernel performs an untimed warm-up invocation before collecting `tic`/`toc` timing samples (3–5 trials, reporting median and min).
- **AOT pure-compute isolation:** `aot_runner.py` compiles both a `1x` executable and a `Nx` looped wrapper to subtract OS `CreateProcess`/`exec` spawn overhead from native binary runtime.
- **Timeouts:**
  - Microbenchmark scripts: `120s` per suite/tier (`core_perf` / `toolbox_perf`).
  - AOT kernels (`runmat-cpu` / `runmat compile`): `90s` per kernel.
  - XL workloads: `90s` per sub-tier, `120s` per file.
  - Standalone `repros/run_repros.py`: `45s` per script (`--timeout N` configurable).
- **Openness to fixes & PRs:** PRs tuning RunMat CLI flags/`runmat.toml` options or contributing new neutral workloads are welcome.
