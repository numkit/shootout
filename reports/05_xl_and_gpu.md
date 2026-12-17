# Pillar 5: XL Tensor, Dense/Sparse Linear Algebra & GPU-Territory Workloads

Heavy ordinary-MATLAB array workloads (no explicit `gpuArray`) comparing CPU SIMD (`numkit`), CPU `faer` (`runmat-cpu`), automatic `wgpu` GPU fusion (`runmat-gpu`), and MATLAB R2025b.

| Workload / Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` R2025b | Best Engine |
|---|---|---:|---:|---:|---:|---|
| `ewise_fusion_f32/M20` | `N=20000000` | 14.63 ms | 1.94 s | 2.74 s | 60.37 ms | **numkit** |
| `ewise_fusion_f32/M5` | `N=5000001` | 3.79 ms | 430.46 ms | 771.83 ms | 20.11 ms | **numkit** |
| `ewise_fusion_f64/M20` | `N=20000000` | 20.94 ms | 2.50 s | 3.60 s | 71.73 ms | **numkit** |
| `ewise_fusion_f64/M5` | `N=5000001` | 6.81 ms | 623.41 ms | 876.81 ms | 28.44 ms | **numkit** |
| `fft_1d_xl/N1M` | `N=1048576` | 4.83 ms | 47.63 ms | 58.94 ms | 5.79 ms | **numkit** |
| `fft_2d_xl/N2048` | `2048x2048` | 11.09 ms | 348.70 ms | 364.41 ms | 22.06 ms | **numkit** |
| `gemm_f32/N1024` | `1024x1024` | 1.91 ms | 4.08 s | 4.20 s | 3.45 ms | **numkit** |
| `gemm_f32/N2048` | `2048x2048` | 16.56 ms | — | — | 17.21 ms | **numkit** |
| `gemm_f64/N1024` | `1024x1024` | 11.83 ms | 3.53 s | 3.52 s | 11.50 ms | **matlab** |
| `gemm_f64/N2048` | `2048x2048` | 36.09 ms | — | — | 48.97 ms | **numkit** |
| `image_4k_pipeline/B4` | `4x2160x3840` | 41.51 ms | 4.68 s | — | 244.56 ms | **numkit** |
| `image_4k_pipeline/B8` | `8x2160x3840` | 83.92 ms | 9.16 s | — | 330.94 ms | **numkit** |
| `linalg_backslash/N1024` | `1024x1024` | 17.93 ms | 1.04 s | 1.03 s | 25.95 ms | **numkit** |
| `linalg_chol/N1024` | `1024x1024` | 3.51 ms | 712.20 ms | 1.37 s | 2.32 ms | **matlab** |
| `linalg_lu/N1024` | `1024x1024` | 17.74 ms | 519.61 ms | 488.29 ms | 25.01 ms | **numkit** |
| `linalg_qr/N1024` | `1024x1024` | 73.99 ms | 2.27 s | 2.01 s | 74.99 ms | **numkit** |
| `linalg_svd/N512` | `512x512` | 16.42 ms | 67.47 ms | 113.50 ms | 13.20 ms | **matlab** |
| `mlp_forward_f32/B1024_D512` | `1024x512,L=8` | 19.62 ms | 5.05 s | 3.62 s | 16.57 ms | **matlab** |
| `mlp_forward_f32/B2048_D512` | `2048x512,L=8` | 31.35 ms | 9.84 s | 8.98 s | 27.05 ms | **matlab** |
| `monte_carlo_gbm/M1M_T64` | `M=1000000,T=64` | 114.33 ms | 17.13 s | — | 549.53 ms | **numkit** |
| `monte_carlo_gbm/M250k_T64` | `M=250000,T=64` | 45.86 ms | 2.88 s | — | 200.86 ms | **numkit** |
| `sparse_poisson_solve/G150` | `22500x22500` | 17.63 ms | 2.12 s | 2.97 s | 46.65 ms | **numkit** |
| `sparse_poisson_solve/G300` | `90000x90000` | 139.37 ms | 15.23 s | 27.01 s | 183.95 ms | **numkit** |
| `stencil2d_f32/N1024_S15` | `1024x1024,S=15` | 114.03 ms | 3.05 s | 3.84 s | 159.31 ms | **numkit** |
| `stencil2d_f32/N512_S10` | `512x512,S=10` | 23.43 ms | 705.75 ms | 814.81 ms | 27.74 ms | **numkit** |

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
