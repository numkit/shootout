# NumKit vs RunMat Shootout

[![License: 0BSD](https://img.shields.io/badge/License-0BSD-blue.svg)](LICENSE)

Reproducible, clean-room (`0BSD`) correctness and performance benchmark comparing **[NumKit](https://github.com/numkit/numkit)** against **[RunMat](https://github.com/runmat-org/runmat)** (CPU + `wgpu` GPU + Cranelift JIT/AOT), anchored to **MATLAB R2025b** ground-truth snapshots from [`numkit/conformance`](https://github.com/numkit/conformance).

> **Scope:** Strictly MATLAB-syntax language semantics, built-in API parity, VM/JIT/AOT execution, CPU/GPU array pipelines, and linear algebra/FFT/sparse solvers. RunMat's CAD/ECAD/FEA subsystems are outside this benchmark. See [METHODOLOGY.md](METHODOLOGY.md) for exact configs, Core vs. Toolbox separation, and tolerances.

## Quick Verification for RunMat (No NumKit or MATLAB Required)

Self-contained **Core MATLAB** repro scripts are in [`repros/`](repros/README.md). Each file embeds its expected MATLAB R2025b answer/checksum and runs directly on `runmat`:

```bash
git clone --recursive https://github.com/numkit/shootout.git
cd shootout
python repros/run_repros.py --runmat-exe /path/to/runmat

# Or run any single Core MATLAB repro directly:
runmat --config repros/runmat_cpu.toml run repros/01_core_language_checks.m
runmat --config repros/runmat_cpu.toml run repros/04_jit_scalar_loops.m
runmat --config repros/runmat_gpu.toml run repros/07_xl_wgpu_monte_carlo.m
```

## Test Environment (Full Benchmark Snapshot)

- **OS:** Windows 11 (AMD64)
- **CPU:** Intel(R) Core(TM) Ultra 9 275HX (24 cores / 24 logical threads)
- **RAM:** 63.4 GiB
- **GPU(s):** Intel(R) Graphics, NVIDIA GeForce RTX 5080 Laptop GPU
- **NumKit:** `NumKit 1.0.0` (`numkit.exe` = 18.19 MB)
- **RunMat:** `runmat 0.7.5` (`runmat.exe` = 852.22 MB, `compat = "matlab"`, see `repros/README.md` for live `v0.7.5` verification)
- **Reference:** MATLAB `R2025b`

## Executive Scorecard

| Evaluation Pillar | NumKit | RunMat (`runmat-cpu` / `runmat-gpu`) | Detailed Report |
|---|---|---|---|
| **1a. Core MATLAB Conformance (156 cases, 0 toolboxes)** | **156/156 (100.0%)** | 89/156 (57.1%) | [01_conformance.md](reports/01_conformance.md) |
| **1b. Full Conformance incl. 9-Toolbox Workflows (174 cases)** | **174/174 (100.0%)** | 90/174 (51.7%) | [01_conformance.md](reports/01_conformance.md) |
| **2a. Core MATLAB API Parity (`core`, 4,486 probes)** | **4,484/4,486 (100.0%)** (754/756 full fns) | 3,303/4,486 (73.6%) (325/756 full fns) | [02_api_parity.md](reports/02_api_parity.md) |
| **2b. 10-Domain API Parity (Core + 9 Toolboxes, 10,404 probes)** | **10,340/10,404 (99.4%)** (1784/1816 full fns) | 5,761/10,404 (55.4%) (410/1816 full fns) | [02_api_parity.md](reports/02_api_parity.md) |
| **3a. Core Micro-Benchmarks (`S / M / L`)** | **73.82x / 29.37x / 29.49x** vs `runmat-cpu` (42/42 ops) | Baseline (`35/42` ops completed) | [03_microbenchmarks.md](reports/03_microbenchmarks.md) |
| **3b. Toolbox Micro-Benchmarks (`S / M / L`)** | **12.98x / 7.07x / 6.38x** vs `runmat-cpu` (27/27 ops) | Baseline (`10/27` ops completed) | [03_microbenchmarks.md](reports/03_microbenchmarks.md) |
| **4. Algorithmic Compute Kernels & AOT (8 kernels)** | **16108.82x** (VM+JIT) / **14607.53x** (`numkit build`) | Cranelift VM+JIT (`runmat compile` blocked on `hdf5.lib`) | [04_aot_and_kernels.md](reports/04_aot_and_kernels.md) |
| **5. XL Tensor, Linalg & GPU Workloads (25 pts)** | **20** overall wins (beats RunMat on 25/25 pts) | CPU=0, GPU=0 overall wins (MATLAB=5) | [05_xl_and_gpu.md](reports/05_xl_and_gpu.md) |
| **6. Startup Latency, Peak RSS & Distribution** | **18.19 MB** bin; CLI 172.86 ms / 12.07 MB RSS (AOT: 10.0 KB, 9.48 ms) | **1198.36 MB** dir; CLI 296.91 ms / 80.19 MB RSS | [06_footprint.md](reports/06_footprint.md) |

## Key Measured Findings

1. **Type-Unboxing JIT/AOT vs Dispatch-Site Cranelift (`16108.82x` geomean on algorithmic kernels):** NumKit's Stage-6 Tiered JIT (`0.167 ms–1.97 ms`) and `numkit build` C++17 transpiler (`8/8` kernels, `10–19 KB` standalone binaries, `0.148 ms–2.44 ms` pure compute) unbox scalars and arrays into native loops. RunMat's Cranelift backend routes semantic sites back through runtime callbacks (`2.04 s–20.37 s` on completed kernels, timing out on 3 of 8 kernels); `runmat compile` also failed on stock Windows due to an external `hdf5.lib` linker dependency (verified on both `0.7.4` and `0.7.5`).
2. **Core MATLAB Conformance & API Parity (`100.0%` vs `57.1%` Core E2E, `99.7%` vs `43.0%` Core API):** On `156` toolbox-free Core MATLAB tests (`01`–`08` + `10_core_workflows`) and `4,486` isolated Core API probes (`756` functions), NumKit passes `100.0%` E2E and `754/756` full Core functions vs `57.1%` E2E and `325/756` in `runmat 0.7.5`. Including all 9 domain toolboxes (`174` E2E cases, `10,404` probes), NumKit achieves `100.0%` E2E and `1,784/1,816` full functions vs `51.7%` and `410/1,816`.
3. **CPU/GPU Array Pipelines & Dense/Sparse Linalg (`25/25` over RunMat, `20/25` overall XL wins):** On ordinary MATLAB array code (no explicit `gpuArray`), NumKit's AVX2 SIMD + supernodal kernels beat both `runmat-cpu` and `runmat-gpu` (`wgpu`) on all `25/25` XL workload points and win `20/25` overall against MATLAB R2025b (`5` MATLAB wins) — including `20M`-element fused math (`14.63 ms`/`20.94 ms` vs RunMat `1.94 s–2.74 s` and `2.50 s–3.60 s` vs MATLAB `60.37 ms`/`71.73 ms`), 4K image batch normalization (`41.51 ms`–`83.92 ms` vs MATLAB `244.56 ms`–`330.94 ms`), Monte Carlo GBM (`114.33 ms` vs MATLAB `549.53 ms`), `1024x1024` dense solve `A\b` (`17.93 ms` vs MATLAB `25.95 ms`), `2048x2048` 2D FFT (`11.09 ms` vs RunMat `348.70 ms` and MATLAB `22.06 ms`), `512x512` `svd` (`16.42 ms` vs RunMat `67.47 ms` and MATLAB `13.20 ms`), and `90,000x90,000` sparse Poisson solve (`139.37 ms` vs MATLAB CHOLMOD `183.95 ms` and RunMat `15.23 s`). On pure-`single` (`f32`) 8-layer MLP inference (`mlp_forward_f32/B2048_D512`, proving `wgpu` GPU activation), `runmat-gpu` drops from `9.84 s` CPU to `8.98 s`, while NumKit CPU finishes in `31.35 ms`. MATLAB R2025b wins `5/25` XL point(s) (`gemm_f64/N1024`, `linalg_chol/N1024`, `linalg_svd/N512`, `mlp_forward_f32/B1024_D512`, `mlp_forward_f32/B2048_D512`).
4. **Distribution, Startup Latency & Memory Footprint:** Standalone `numkit.exe` is `18.19 MB` (`10–19 KB` for `numkit build` binaries), cold-starting in `172.86 ms` at `12.07 MB` Peak RSS (`318.9 MB` on 20M `f32` array math), compared to `runmat.exe` at `852.22 MB` (`1198.36 MB` full runtime+AOT pack), `296.91 ms` CLI / `80.19 MB` RSS (`686.08 MB` on 20M `f32`).

## Reproducing Full Benchmark Locally (Linux / macOS / Windows)

```bash
# 1. Clone with the clean-room MATLAB R2025b conformance submodule
git clone --recursive https://github.com/numkit/shootout.git
cd shootout

# 2. Download RunMat + AOT runtime pack isolated into .tools/runmat/
python scripts/setup_runmat.py

# 3a. Run standalone Core MATLAB repros only (no NumKit/MATLAB needed)
python shootout.py repro

# 3b. Run RunMat-only full 5 pillars against committed MATLAB R2025b snapshots
python shootout.py all --engines runmat-cpu,runmat-gpu --no-matlab

# 3c. Run all available engines (NumKit, RunMat, MATLAB) and regenerate reports
python shootout.py all
```

See `python shootout.py --help` and [METHODOLOGY.md](METHODOLOGY.md) for individual pillars (`conformance`, `api`, `microbench`, `aot`, `xl`, `footprint`, `repro`, `report`).
