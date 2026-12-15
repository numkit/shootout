# NumKit vs RunMat Shootout

[![License: 0BSD](https://img.shields.io/badge/License-0BSD-blue.svg)](LICENSE)

Reproducible, clean-room (`0BSD`) correctness and performance benchmark comparing **[NumKit](https://github.com/numkit/numkit)** against **[RunMat](https://github.com/runmat-org/runmat)** (CPU + `wgpu` GPU + Cranelift JIT/AOT), anchored to **MATLAB R2025b** ground-truth snapshots on the same host.

> **Scope:** Strictly MATLAB-syntax language semantics, built-in API parity, VM/JIT/AOT execution, CPU/GPU array pipelines, and linear algebra/FFT/sparse solvers. RunMat's CAD/ECAD/FEA subsystems are outside this benchmark.

## Test Environment

- **OS:** Windows 11 (AMD64)
- **CPU:** Intel(R) Core(TM) Ultra 9 275HX (24 cores / 24 logical threads)
- **RAM:** 63.4 GiB
- **GPU(s):** Intel(R) Graphics, NVIDIA GeForce RTX 5080 Laptop GPU
- **NumKit:** `NumKit 1.0.0` (`numkit.exe` = 20.38 MB)
- **RunMat:** `runmat 0.7.4` (`runmat.exe` = 849.41 MB, `compat = "matlab"`)
- **Reference:** MATLAB `R2025b`

## Executive Scorecard

| Evaluation Pillar | NumKit | RunMat (`runmat-cpu` / `runmat-gpu`) | Detailed Report |
|---|---|---|---|
| **1. Language, VM, OOP & Workflows (168 cases)** | **167/168 (99.4%)** | 88/168 (52.4%) | [01_conformance.md](reports/01_conformance.md) |
| **2. 5-Axis API Parity (10 domains, 10,404 probes)** | **10,338/10,404 (99.4%)** (1782/1816 full fns) | 5,761/10,404 (55.4%) (410/1816 full fns) | [02_api_parity.md](reports/02_api_parity.md) |
| **3a. Core Micro-Benchmarks (`S / M / L`)** | **91.0x / 18.14x / 23.41x** vs `runmat-cpu` (42/42 ops) | Baseline (`35/42` ops completed) | [03_microbenchmarks.md](reports/03_microbenchmarks.md) |
| **3b. Toolbox Micro-Benchmarks (`S / M / L`)** | **19.68x / 9.73x / 8.63x** vs `runmat-cpu` (27/27 ops) | Baseline (`10/27` ops completed) | [03_microbenchmarks.md](reports/03_microbenchmarks.md) |
| **4. Algorithmic Compute Kernels & AOT (8 kernels)** | **2539.36x** (VM+JIT) / **789.15x** (`numkit build`) | Cranelift VM+JIT (`runmat compile` blocked on `hdf5.lib`) | [04_aot_and_kernels.md](reports/04_aot_and_kernels.md) |
| **5. XL Tensor, Linalg & GPU Workloads (21 pts)** | 4 overall wins (beats RunMat on 19/21 pts) | CPU=0, GPU=0 overall wins (MATLAB=17) | [05_xl_and_gpu.md](reports/05_xl_and_gpu.md) |

## Key Measured Findings

1. **Type-Unboxing JIT/AOT vs Dispatch-Site Cranelift (`2539.36x` geomean on algorithmic kernels):** NumKit's Stage-6 Tiered JIT (`0.38–96.2 ms`) and `numkit build` C++17 transpiler (`10–18 KB` standalone binaries, `7.7–22.9 ms` pure compute) unbox scalars and arrays into native loops. RunMat's Cranelift backend routes semantic sites back through runtime callbacks, running `211x–7247x` slower on pure-`.m` loop kernels (`2.04–20.37 s`) and timing out on 3 of 8 kernels; `runmat compile` also failed on stock Windows due to an external `hdf5.lib` linker dependency.
2. **MATLAB Language & 9-Toolbox Parity (`99.4%` vs `52.4%` conformance, `99.4%` vs `55.4%` API):** On 168 end-to-end tests and 10,404 isolated 5-axis API probes across Core + 9 Toolboxes (`signal`, `stats`, `image`, `comm`, `control`, `wavelet`, `audio`, `optim`, `cas`), NumKit matches MATLAB R2025b on `1,782/1,816` functions with full signature parity, vs `410/1,816` in RunMat v0.7.4.
3. **CPU/GPU Array Pipelines & Dense/Sparse Linalg:** On ordinary MATLAB array code (no explicit `gpuArray`), NumKit's Highway SIMD kernels beat both `runmat-cpu` and `runmat-gpu` (RTX 5080 `wgpu`) on 19 of 21 XL workload points — including `20M`-element fused math (`116–133 ms` vs `1.94–3.60 s`), `1M`-path Monte-Carlo (`577 ms` vs `17.13 s`), 4K image batch normalization (`463–1005 ms` vs `4.68–9.16 s`), `2048x2048` 2D FFT (`11.4 ms` vs `348.7 ms`, beating MATLAB's `22.1 ms`), and `1024x1024` GEMM/LU/QR/Chol (`9x–76x` faster than RunMat). RunMat outperformed NumKit on `512x512` `svd` (`67.5 ms` vs `103.2 ms`) and `90,000x90,000` sparse Poisson solve (`15.23 s` vs `17.72 s`), while MATLAB R2025b remains fastest on large multi-threaded BLAS/LAPACK and sparse direct solves.
4. **Distribution Footprint:** Standalone `numkit.exe` is `20.4 MB` (`10–18 KB` for `numkit build` executables), compared to `runmat.exe` at `849.4 MB` (plus DLLs and a `270 MB` AOT runtime pack).

## Reproducing Locally

```powershell
# 1. Download and verify RunMat v0.7.4 (+ AOT pack) isolated into .tools/runmat/
python scripts/setup_runmat.py

# 2. Run all 5 evaluation pillars and regenerate reports
python shootout.py all
```

See `python shootout.py --help` for running individual pillars (`conformance`, `api`, `microbench`, `aot`, `xl`, `report`).
