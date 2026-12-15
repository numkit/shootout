# Pillar 5: XL Tensor, Dense/Sparse Linear Algebra & GPU-Territory Workloads

Heavy ordinary-MATLAB array workloads (no explicit `gpuArray`) comparing CPU SIMD (`numkit`), CPU `faer` (`runmat-cpu`), automatic `wgpu` GPU fusion (`runmat-gpu`), and MATLAB R2025b.

| Workload / Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` R2025b | Best Engine |
|---|---|---:|---:|---:|---:|---|
| `ewise_fusion_f32/M20` | `N=20000000` | 132.60 ms | 1.94 s | 2.74 s | 60.37 ms | **matlab** |
| `ewise_fusion_f32/M5` | `N=5000001` | 20.83 ms | 430.46 ms | 771.83 ms | 20.11 ms | **matlab** |
| `ewise_fusion_f64/M20` | `N=20000000` | 116.37 ms | 2.50 s | 3.60 s | 71.73 ms | **matlab** |
| `ewise_fusion_f64/M5` | `N=5000001` | 24.95 ms | 623.41 ms | 876.81 ms | 28.44 ms | **numkit** |
| `fft_1d_xl/N1M` | `N=1048576` | 1.88 ms | 47.63 ms | 58.94 ms | 5.79 ms | **numkit** |
| `fft_2d_xl/N2048` | `2048x2048` | 11.38 ms | 348.70 ms | 364.41 ms | 22.06 ms | **numkit** |
| `gemm_f32/N1024` | `1024x1024` | 53.67 ms | 4.08 s | 4.20 s | 3.45 ms | **matlab** |
| `gemm_f32/N2048` | `2048x2048` | 263.77 ms | — | — | 17.21 ms | **matlab** |
| `gemm_f64/N1024` | `1024x1024` | 78.26 ms | 3.53 s | 3.52 s | 11.50 ms | **matlab** |
| `gemm_f64/N2048` | `2048x2048` | 583.66 ms | — | — | 48.97 ms | **matlab** |
| `image_4k_pipeline/B4` | `4x2160x3840` | 462.78 ms | 4.68 s | — | 244.56 ms | **matlab** |
| `image_4k_pipeline/B8` | `8x2160x3840` | 1.01 s | 9.16 s | — | 330.94 ms | **matlab** |
| `linalg_backslash/N1024` | `1024x1024` | 76.22 ms | 1.04 s | 1.03 s | 25.95 ms | **matlab** |
| `linalg_chol/N1024` | `1024x1024` | 21.98 ms | 712.20 ms | 1.37 s | 2.32 ms | **matlab** |
| `linalg_lu/N1024` | `1024x1024` | 58.05 ms | 519.61 ms | 488.29 ms | 25.01 ms | **matlab** |
| `linalg_qr/N1024` | `1024x1024` | 221.13 ms | 2.27 s | 2.01 s | 74.99 ms | **matlab** |
| `linalg_svd/N512` | `512x512` | 103.16 ms | 67.47 ms | 113.50 ms | 13.20 ms | **matlab** |
| `monte_carlo_gbm/M1M_T64` | `M=1000000,T=64` | 576.59 ms | 17.13 s | — | 549.53 ms | **matlab** |
| `monte_carlo_gbm/M250k_T64` | `M=250000,T=64` | 195.48 ms | 2.88 s | — | 200.86 ms | **numkit** |
| `sparse_poisson_solve/G150` | `22500x22500` | 409.25 ms | 2.12 s | 2.97 s | 46.65 ms | **matlab** |
| `sparse_poisson_solve/G300` | `90000x90000` | 17.72 s | 15.23 s | 27.01 s | 183.95 ms | **matlab** |

## Errors / Unsupported Workloads

- `runmat-cpu` / `xl05_gemm_dense`: timeout (120s)
- `runmat-cpu` / `xl05_gemm_dense:run_gemm('gemm_f64', 'N2048', 2048, false);`: timeout (90s)
- `runmat-cpu` / `xl05_gemm_dense:run_gemm('gemm_f32', 'N2048', 2048, true);`: timeout (90s)
- `runmat-gpu` / `xl03_monte_carlo_gbm`: timeout (120s)
- `runmat-gpu` / `xl03_monte_carlo_gbm:run_mc('M250k_T64', 250000, 64);`: timeout (90s)
- `runmat-gpu` / `xl03_monte_carlo_gbm:run_mc('M1M_T64', 1000000, 64);`: timeout (90s)
- `runmat-gpu` / `xl04_image_4k_pipeline`: timeout (120s)
- `runmat-gpu` / `xl04_image_4k_pipeline:run_4k('B4', 4, 2160, 3840);`: timeout (90s)
- `runmat-gpu` / `xl04_image_4k_pipeline:run_4k('B8', 8, 2160, 3840);`: timeout (90s)
- `runmat-gpu` / `xl05_gemm_dense`: timeout (120s)
- `runmat-gpu` / `xl05_gemm_dense:run_gemm('gemm_f64', 'N2048', 2048, false);`: timeout (90s)
- `runmat-gpu` / `xl05_gemm_dense:run_gemm('gemm_f32', 'N2048', 2048, true);`: timeout (90s)
