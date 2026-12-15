# Pillar 3: Atomic Micro-Benchmarks (`S / M / L`)

Evaluates `core_perf.m` (42 operations × 3 size tiers = 126 pts) and `toolbox_perf.m` (27 operations × 3 size tiers = 81 pts).
Ratios compare `numkit` vs `runmat-cpu` (`> 1.00x` means NumKit is faster) and each engine vs local MATLAB R2025b.

## Suite: `core` (expected 42 ops)

| Engine | Ops Completed | Points Completed | Wall Time (s) |
|---|---:|---:|---:|
| `numkit` | 42 / 42 | 126 | 19.48 |
| `runmat-cpu` | 35 / 42 | 105 | 339.19 |
| `matlab` | 42 / 42 | 126 | 10.41 |
| `matlab_baseline` | 42 / 42 | 126 | 10.08 |

### Geometric Mean Speedup (`core`)

| Comparison | Tier `S` | Tier `M` | Tier `L` | Overall |
|---|---:|---:|---:|---:|
| `numkit` vs `runmat-cpu` (>1x = NumKit faster) | **96.23x** | **29.50x** | **40.31x** | **48.55x** |
| `numkit` vs `matlab` (>1x = NumKit faster) | **0.33x** | **0.30x** | **0.44x** | **0.35x** |
| `runmat-cpu` vs `matlab` (>1x = RunMat faster) | **0.01x** | **0.02x** | **0.02x** | **0.02x** |

### Category Geomean (`numkit` / `runmat-cpu`, >1x = NumKit faster)

| Category | Tier `S` | Tier `M` | Tier `L` |
|---|---:|---:|---:|
| `data_text` | 44.62x | 8.38x | 8.33x |
| `ewise_math` | 152.37x | 22.06x | 33.26x |
| `indexing_mem` | 149.81x | 51.17x | 92.91x |
| `linalg_dense` | 85.88x | 31.79x | 34.09x |
| `oop_containers` | 353.89x | 337.53x | 391.42x |
| `sparse_fft_ode_str` | 50.05x | 17.48x | 37.49x |
| `vm_loops` | 231.30x | 251.80x | 232.68x |

### Per-Operation Results (Median Time)

| Operation | Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` | `numkit` vs `runmat-cpu` |
|---|---|---|---:|---:|---:|---:|---:|
| `data_text/accumarray_sum` | `S` | `N=256` | 1.72 us | 0.095 ms | — | 0.60 us | **55.41x** |
| `data_text/accumarray_sum` | `M` | `N=16384` | 0.026 ms | 1.58 ms | — | 0.018 ms | **60.83x** |
| `data_text/accumarray_sum` | `L` | `N=262144` | 0.192 ms | 30.25 ms | — | 0.353 ms | **157.78x** |
| `data_text/interp1_linear` | `S` | `Q=128` | 1.29 us | 0.092 ms | — | 6.11 us | **70.83x** |
| `data_text/interp1_linear` | `M` | `Q=4096` | 0.012 ms | 0.194 ms | — | 0.030 ms | **15.56x** |
| `data_text/interp1_linear` | `L` | `Q=65536` | 0.136 ms | 1.85 ms | — | 0.089 ms | **13.60x** |
| `data_text/ismember_1d` | `S` | `N=128` | 1.76 us | 0.065 ms | — | 2.23 us | **36.98x** |
| `data_text/ismember_1d` | `M` | `N=8192` | 0.115 ms | 0.390 ms | — | 0.060 ms | **3.39x** |
| `data_text/ismember_1d` | `L` | `N=131072` | 3.19 ms | 7.31 ms | — | 0.878 ms | **2.29x** |
| `data_text/sort_1d` | `S` | `N=128` | 3.22 us | 0.081 ms | — | 0.59 us | **24.99x** |
| `data_text/sort_1d` | `M` | `N=8192` | 0.080 ms | 0.561 ms | — | 0.128 ms | **7.02x** |
| `data_text/sort_1d` | `L` | `N=131072` | 0.587 ms | 8.96 ms | — | 1.87 ms | **15.26x** |
| `data_text/sortrows_2d` | `S` | `128x2` | 3.07 us | 0.145 ms | — | 2.39 us | **47.36x** |
| `data_text/sortrows_2d` | `M` | `8192x2` | 0.677 ms | 2.41 ms | — | 0.304 ms | **3.56x** |
| `data_text/sortrows_2d` | `L` | `131072x2` | 14.99 ms | 34.68 ms | — | 4.85 ms | **2.31x** |
| `data_text/unique_1d` | `S` | `N=128` | 1.50 us | 0.069 ms | — | 2.11 us | **45.97x** |
| `data_text/unique_1d` | `M` | `N=8192` | 0.267 ms | 1.15 ms | — | 0.090 ms | **4.31x** |
| `data_text/unique_1d` | `L` | `N=131072` | 5.45 ms | 10.44 ms | — | 2.02 ms | **1.92x** |
| `ewise_math/broadcast_2d` | `S` | `16x16` | 0.58 us | 0.069 ms | — | 0.28 us | **117.90x** |
| `ewise_math/broadcast_2d` | `M` | `192x192` | 0.027 ms | 0.547 ms | — | 7.61 us | **20.25x** |
| `ewise_math/broadcast_2d` | `L` | `1024x1024` | 0.283 ms | 17.55 ms | — | 0.093 ms | **62.00x** |
| `ewise_math/conv_1d` | `S` | `N=128,K=16` | 1.12 us | 0.088 ms | — | 0.94 us | **78.14x** |
| `ewise_math/conv_1d` | `M` | `N=4096,K=64` | 0.088 ms | 0.567 ms | — | 0.022 ms | **6.44x** |
| `ewise_math/conv_1d` | `L` | `N=65536,K=128` | 2.54 ms | 12.14 ms | — | 0.103 ms | **4.78x** |
| `ewise_math/ewise_complex_arith` | `S` | `16x16` | 1.54 us | 0.110 ms | — | 2.56 us | **71.36x** |
| `ewise_math/ewise_complex_arith` | `M` | `160x160` | 0.092 ms | 5.68 ms | — | 0.018 ms | **61.65x** |
| `ewise_math/ewise_complex_arith` | `L` | `896x896` | 0.951 ms | 17.48 ms | — | 0.619 ms | **18.39x** |
| `ewise_math/ewise_real_fused` | `S` | `16x16` | 0.59 us | 1.02 ms | — | 0.08 us | **1736.90x** |
| `ewise_math/ewise_real_fused` | `M` | `160x160` | 0.059 ms | 2.20 ms | — | 9.23 us | **37.03x** |
| `ewise_math/ewise_real_fused` | `L` | `1024x1024` | 0.489 ms | 48.94 ms | — | 0.161 ms | **99.99x** |
| `ewise_math/reduce_sum_max` | `S` | `16x16` | 1.21 us | 0.082 ms | — | 0.49 us | **67.45x** |
| `ewise_math/reduce_sum_max` | `M` | `192x192` | 0.039 ms | 0.716 ms | — | 0.016 ms | **18.30x** |
| `ewise_math/reduce_sum_max` | `L` | `1024x1024` | 0.502 ms | 17.36 ms | — | 0.122 ms | **34.59x** |
| `ewise_math/transcendental_sin_exp` | `S` | `16x16` | 1.13 us | 0.184 ms | — | 3.50 us | **162.50x** |
| `ewise_math/transcendental_sin_exp` | `M` | `160x160` | 0.080 ms | 1.70 ms | — | 0.049 ms | **21.17x** |
| `ewise_math/transcendental_sin_exp` | `L` | `896x896` | 0.493 ms | 35.38 ms | — | 3.01 ms | **71.83x** |
| `indexing_mem/linear_gather_scatter` | `S` | `N=256` | 2.12 us | 0.148 ms | — | 1.42 us | **69.85x** |
| `indexing_mem/linear_gather_scatter` | `M` | `N=16384` | 0.047 ms | 1.97 ms | — | 0.057 ms | **42.00x** |
| `indexing_mem/linear_gather_scatter` | `L` | `N=524288` | 3.60 ms | 55.84 ms | — | 6.69 ms | **15.49x** |
| `indexing_mem/logical_mask_index` | `S` | `24x24` | 1.49 us | 0.155 ms | — | 1.52 us | **103.68x** |
| `indexing_mem/logical_mask_index` | `M` | `192x192` | 0.052 ms | 3.04 ms | — | 0.085 ms | **58.80x** |
| `indexing_mem/logical_mask_index` | `L` | `896x896` | 2.23 ms | 50.15 ms | — | 6.42 ms | **22.46x** |
| `indexing_mem/permute_3d` | `S` | `16x16x16` | 3.27 us | 0.080 ms | — | 1.51 us | **24.52x** |
| `indexing_mem/permute_3d` | `M` | `64x64x64` | 0.121 ms | 3.91 ms | — | 1.04 ms | **32.40x** |
| `indexing_mem/permute_3d` | `L` | `160x160x160` | 1.74 ms | 53.84 ms | — | 6.73 ms | **30.87x** |
| `indexing_mem/slice2d_axpy` | `S` | `24x24` | 3.86 us | 3.30 ms | — | 0.81 us | **853.21x** |
| `indexing_mem/slice2d_axpy` | `M` | `160x160` | 0.134 ms | 127.44 ms | — | 0.015 ms | **952.57x** |
| `indexing_mem/slice2d_axpy` | `L` | `640x640` | 0.387 ms | 4.36 s | — | 1.37 ms | **11255.47x** |
| `indexing_mem/transpose_2d` | `S` | `32x32` | 0.78 us | 0.390 ms | — | 0.22 us | **497.91x** |
| `indexing_mem/transpose_2d` | `M` | `256x256` | 0.210 ms | 0.964 ms | — | 0.020 ms | **4.60x** |
| `indexing_mem/transpose_2d` | `L` | `1024x1024` | 0.450 ms | 25.79 ms | — | 1.69 ms | **57.26x** |
| `linalg_dense/backslash_dense` | `S` | `16x16` | 1.54 us | 0.068 ms | — | 2.24 us | **44.26x** |
| `linalg_dense/backslash_dense` | `M` | `128x128` | 0.084 ms | 1.64 ms | — | 0.123 ms | **19.61x** |
| `linalg_dense/backslash_dense` | `L` | `512x512` | 4.69 ms | 218.21 ms | — | 4.77 ms | **46.49x** |
| `linalg_dense/chol_factor` | `S` | `16x16` | 0.99 us | 0.112 ms | — | 0.43 us | **112.72x** |
| `linalg_dense/chol_factor` | `M` | `128x128` | 0.038 ms | 1.23 ms | — | 0.051 ms | **32.24x** |
| `linalg_dense/chol_factor` | `L` | `512x512` | 1.25 ms | 47.82 ms | — | 1.33 ms | **38.29x** |
| `linalg_dense/eig_sym_values` | `S` | `16x16` | 6.37 us | 1.12 ms | — | 5.42 us | **175.79x** (!) |
| `linalg_dense/eig_sym_values` | `M` | `96x96` | 0.212 ms | 5.43 ms | — | 0.152 ms | **25.55x** (!) |
| `linalg_dense/eig_sym_values` | `L` | `256x256` | 2.50 ms | 46.64 ms | — | 2.68 ms | **18.65x** (!) |
| `linalg_dense/gemm_complex` | `S` | `16x16` | 2.21 us | 0.882 ms | — | 0.78 us | **398.81x** |
| `linalg_dense/gemm_complex` | `M` | `128x128` | 0.085 ms | 5.99 ms | — | 0.063 ms | **70.70x** |
| `linalg_dense/gemm_complex` | `L` | `384x384` | 1.69 ms | 131.87 ms | — | 2.11 ms | **78.18x** |
| `linalg_dense/gemm_real` | `S` | `16x16` | 0.43 us | 0.043 ms | — | 0.23 us | **98.59x** |
| `linalg_dense/gemm_real` | `M` | `128x128` | 0.023 ms | 3.52 ms | — | 0.023 ms | **153.00x** |
| `linalg_dense/gemm_real` | `L` | `512x512` | 0.625 ms | 146.29 ms | — | 1.61 ms | **233.96x** |
| `linalg_dense/lu_factor` | `S` | `16x16` | 1.79 us | 0.063 ms | — | 1.07 us | **35.34x** |
| `linalg_dense/lu_factor` | `M` | `128x128` | 0.053 ms | 0.925 ms | — | 0.059 ms | **17.41x** |
| `linalg_dense/lu_factor` | `L` | `384x384` | 2.38 ms | 31.73 ms | — | 1.45 ms | **13.36x** |
| `linalg_dense/qr_factor` | `S` | `16x16` | 3.78 us | 0.575 ms | — | 0.014 ms | **152.30x** |
| `linalg_dense/qr_factor` | `M` | `112x112` | 0.277 ms | 3.73 ms | — | 0.345 ms | **13.46x** |
| `linalg_dense/qr_factor` | `L` | `320x320` | 4.24 ms | 44.96 ms | — | 1.65 ms | **10.62x** |
| `linalg_dense/svd_values` | `S` | `16x16` | 5.53 us | 0.181 ms | — | 0.030 ms | **32.65x** |
| `linalg_dense/svd_values` | `M` | `80x80` | 0.089 ms | 1.82 ms | — | 0.229 ms | **20.48x** |
| `linalg_dense/svd_values` | `L` | `224x224` | 1.34 ms | 15.58 ms | — | 1.85 ms | **11.58x** |
| `oop_containers/cell_brace_rw` | `S` | `ops=64` | 8.82 us | 9.98 ms | — | 8.67 us | **1130.75x** |
| `oop_containers/cell_brace_rw` | `M` | `ops=512` | 0.074 ms | 66.74 ms | — | 0.057 ms | **896.55x** |
| `oop_containers/cell_brace_rw` | `L` | `ops=4096` | 0.525 ms | 504.16 ms | — | 0.450 ms | **959.51x** |
| `oop_containers/classdef_handle_method` | `S` | `calls=100` | 0.217 ms | — | — | 3.50 us | — |
| `oop_containers/classdef_handle_method` | `M` | `calls=1000` | 2.23 ms | — | — | 0.024 ms | — |
| `oop_containers/classdef_handle_method` | `L` | `calls=8000` | 17.87 ms | — | — | 0.230 ms | — |
| `oop_containers/classdef_value_method` | `S` | `calls=100` | 0.165 ms | — | — | 3.70 us | — |
| `oop_containers/classdef_value_method` | `M` | `calls=1000` | 1.75 ms | — | — | 0.025 ms | — |
| `oop_containers/classdef_value_method` | `L` | `calls=8000` | 11.93 ms | — | — | 0.234 ms | — |
| `oop_containers/feval_indirect` | `S` | `calls=200` | 0.604 ms | — | — | 1.88 us | — |
| `oop_containers/feval_indirect` | `M` | `calls=2000` | 5.90 ms | — | — | 0.018 ms | — |
| `oop_containers/feval_indirect` | `L` | `calls=16000` | 48.65 ms | — | — | 0.147 ms | — |
| `oop_containers/struct_field_rw` | `S` | `ops=64` | 0.027 ms | 3.04 ms | — | 0.012 ms | **110.76x** |
| `oop_containers/struct_field_rw` | `M` | `ops=512` | 0.155 ms | 19.64 ms | — | 0.077 ms | **127.07x** |
| `oop_containers/struct_field_rw` | `L` | `ops=4096` | 0.947 ms | 151.28 ms | — | 0.651 ms | **159.67x** |
| `sparse_fft_ode_str/fft2_2d_real` | `S` | `16x16` | 1.84 us | 0.057 ms | — | 1.26 us | **31.15x** |
| `sparse_fft_ode_str/fft2_2d_real` | `M` | `128x128` | 0.040 ms | 0.215 ms | — | 0.073 ms | **5.36x** |
| `sparse_fft_ode_str/fft2_2d_real` | `L` | `512x512` | 0.282 ms | 11.96 ms | — | 1.82 ms | **42.48x** |
| `sparse_fft_ode_str/fft_1d_complex` | `S` | `N=256` | 2.58 us | 0.075 ms | — | 0.58 us | **29.09x** |
| `sparse_fft_ode_str/fft_1d_complex` | `M` | `N=16384` | 0.073 ms | 0.301 ms | — | 0.051 ms | **4.12x** |
| `sparse_fft_ode_str/fft_1d_complex` | `L` | `N=262144` | 0.253 ms | 10.84 ms | — | 1.41 ms | **42.85x** |
| `sparse_fft_ode_str/ode45_integrate` | `S` | `T=2` | 0.278 ms | 79.42 ms | — | 1.36 ms | **286.11x** |
| `sparse_fft_ode_str/ode45_integrate` | `M` | `T=16` | 1.82 ms | 563.50 ms | — | 0.266 ms | **309.68x** |
| `sparse_fft_ode_str/ode45_integrate` | `L` | `T=80` | 8.61 ms | 2.79 s | — | 1.26 ms | **324.03x** |
| `sparse_fft_ode_str/sparse_backslash` | `S` | `64x64` | 0.015 ms | 0.314 ms | — | 0.012 ms | **21.23x** |
| `sparse_fft_ode_str/sparse_backslash` | `M` | `576x576` | 0.468 ms | 5.99 ms | — | 0.200 ms | **12.78x** |
| `sparse_fft_ode_str/sparse_backslash` | `L` | `2704x2704` | 2.40 ms | 52.66 ms | — | 1.14 ms | **21.92x** |
| `sparse_fft_ode_str/sparse_spmv` | `S` | `64x64` | 0.50 us | 0.088 ms | — | 0.23 us | **177.90x** |
| `sparse_fft_ode_str/sparse_spmv` | `M` | `1024x1024` | 4.20 us | 0.299 ms | — | 2.40 us | **71.19x** |
| `sparse_fft_ode_str/sparse_spmv` | `L` | `6400x6400` | 0.025 ms | 1.46 ms | — | 0.015 ms | **58.87x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `S` | `items=16` | 0.010 ms | 0.163 ms | — | 0.011 ms | **16.06x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `M` | `items=128` | 0.069 ms | 0.314 ms | — | 0.049 ms | **4.58x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `L` | `items=1024` | 0.532 ms | 1.94 ms | — | 0.354 ms | **3.65x** |
| `vm_loops/anon_closure_call` | `S` | `calls=200` | 16.46 ms | — | — | 4.90 us | — |
| `vm_loops/anon_closure_call` | `M` | `calls=2000` | 149.80 ms | — | — | 0.048 ms | — |
| `vm_loops/anon_closure_call` | `L` | `calls=20000` | 1.12 s | — | — | 0.474 ms | — |
| `vm_loops/cow_inplace_mutation` | `S` | `N=256,K=64` | 5.78 us | — | — | 0.12 us | — |
| `vm_loops/cow_inplace_mutation` | `M` | `N=32768,K=512` | 0.048 ms | — | — | 5.69 us | — |
| `vm_loops/cow_inplace_mutation` | `L` | `N=524288,K=2048` | 0.346 ms | — | — | 1.19 ms | — |
| `vm_loops/horzcat_append` | `S` | `len=64` | 4.38 us | 0.990 ms | — | 0.014 ms | **226.26x** |
| `vm_loops/horzcat_append` | `M` | `len=512` | 0.027 ms | 7.42 ms | — | 0.108 ms | **275.21x** |
| `vm_loops/horzcat_append` | `L` | `len=4096` | 0.197 ms | 54.71 ms | — | 0.755 ms | **277.82x** |
| `vm_loops/local_fn_call` | `S` | `calls=200` | 13.98 ms | — | — | 1.49 us | — |
| `vm_loops/local_fn_call` | `M` | `calls=2000` | 82.56 ms | — | — | 0.015 ms | — |
| `vm_loops/local_fn_call` | `L` | `calls=20000` | 932.43 ms | — | — | 0.145 ms | — |
| `vm_loops/scalar_loop` | `S` | `N=500` | 0.032 ms | 7.46 ms | — | 4.30 us | **236.45x** |
| `vm_loops/scalar_loop` | `M` | `N=10000` | 0.580 ms | 133.69 ms | — | 0.153 ms | **230.38x** |
| `vm_loops/scalar_loop` | `L` | `N=200000` | 13.52 ms | 2.63 s | — | 4.00 ms | **194.87x** |
| `vm_loops/stencil_2d` | `S` | `16x16` | 0.035 ms | — | — | 4.50 us | — |
| `vm_loops/stencil_2d` | `M` | `64x64` | 0.601 ms | — | — | 0.027 ms | — |
| `vm_loops/stencil_2d` | `L` | `192x192` | 6.42 ms | — | — | 0.257 ms | — |

## Suite: `toolboxes` (expected 27 ops)

| Engine | Ops Completed | Points Completed | Wall Time (s) |
|---|---:|---:|---:|
| `numkit` | 27 / 27 | 81 | 7.66 |
| `runmat-cpu` | 10 / 27 | 30 | 364.43 |
| `matlab` | 27 / 27 | 81 | 20.94 |
| `matlab_baseline` | 27 / 27 | 81 | 14.941 |

### Geometric Mean Speedup (`toolboxes`)

| Comparison | Tier `S` | Tier `M` | Tier `L` | Overall |
|---|---:|---:|---:|---:|
| `numkit` vs `runmat-cpu` (>1x = NumKit faster) | **14.14x** | **7.28x** | **6.91x** | **8.93x** |
| `numkit` vs `matlab` (>1x = NumKit faster) | **15.26x** | **1.77x** | **1.25x** | **3.23x** |
| `runmat-cpu` vs `matlab` (>1x = RunMat faster) | **0.50x** | **0.14x** | **0.09x** | **0.18x** |

### Category Geomean (`numkit` / `runmat-cpu`, >1x = NumKit faster)

| Category | Tier `S` | Tier `M` | Tier `L` |
|---|---:|---:|---:|
| `audio` | — | — | — |
| `cas` | — | — | — |
| `comm` | — | — | — |
| `control` | — | — | — |
| `image` | 9.40x | 9.12x | 6.23x |
| `optim` | 19.41x | 30.89x | 54.16x |
| `signal` | 17.04x | 8.43x | 4.31x |
| `stats` | 13.48x | 2.94x | 3.30x |
| `wavelet` | — | — | — |

### Per-Operation Results (Median Time)

| Operation | Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` | `numkit` vs `runmat-cpu` |
|---|---|---|---:|---:|---:|---:|---:|
| `audio/mel_spectrogram` | `S` | `N=2048` | 0.060 ms | — | — | 1.08 ms | — |
| `audio/mel_spectrogram` | `M` | `N=16384` | 0.189 ms | — | — | 1.03 ms | — |
| `audio/mel_spectrogram` | `L` | `N=131072` | 1.69 ms | — | — | 6.29 ms | — |
| `audio/mfcc_extract` | `S` | `N=2048` | 0.097 ms | — | — | 0.579 ms | — |
| `audio/mfcc_extract` | `M` | `N=16384` | 0.462 ms | — | — | 0.705 ms | — |
| `audio/mfcc_extract` | `L` | `N=131072` | 3.26 ms | — | — | 4.94 ms | — |
| `cas/sym_jacobian_eval` | `S` | `dim=3` | 0.045 ms | — | — | 8.31 ms | — |
| `cas/sym_jacobian_eval` | `M` | `dim=6` | 0.120 ms | — | — | 10.40 ms | — |
| `cas/sym_jacobian_eval` | `L` | `dim=12` | 0.388 ms | — | — | 43.45 ms | — |
| `cas/sym_poly_expand_diff` | `S` | `deg=4` | 0.037 ms | — | — | 6.28 ms | — |
| `cas/sym_poly_expand_diff` | `M` | `deg=10` | 0.150 ms | — | — | 5.31 ms | — |
| `cas/sym_poly_expand_diff` | `L` | `deg=20` | 0.563 ms | — | — | 5.23 ms | — |
| `comm/conv_viterbi_k7` | `S` | `bits=64` | 0.057 ms | — | — | 0.456 ms | — |
| `comm/conv_viterbi_k7` | `M` | `bits=1024` | 0.882 ms | — | — | 0.831 ms | — |
| `comm/conv_viterbi_k7` | `L` | `bits=8192` | 7.67 ms | — | — | 6.07 ms | — |
| `comm/ofdm_mod_demod` | `S` | `64fft,4sym` | 0.013 ms | — | — | 0.257 ms | — |
| `comm/ofdm_mod_demod` | `M` | `64fft,64sym` | 0.094 ms | — | — | 0.282 ms | — |
| `comm/ofdm_mod_demod` | `L` | `64fft,512sym` | 0.711 ms | — | — | 0.725 ms | — |
| `comm/qam16_mod_demod` | `S` | `bits=256` | 0.017 ms | — | — | 0.628 ms | — |
| `comm/qam16_mod_demod` | `M` | `bits=16384` | 0.741 ms | — | — | 1.08 ms | — |
| `comm/qam16_mod_demod` | `L` | `bits=262144` | 6.74 ms | — | — | 8.72 ms | — |
| `control/care_lqr_solve` | `S` | `n=4,m=2` | 0.028 ms | — | — | 0.842 ms | — |
| `control/care_lqr_solve` | `M` | `n=16,m=2` | 2.65 ms | — | — | 2.32 ms | — |
| `control/care_lqr_solve` | `L` | `n=48,m=2` | 4.46 ms | — | — | 10.27 ms | — |
| `control/freqresp_mimo` | `S` | `6st,Nw=16` | 0.062 ms | — | — | 0.685 ms | — |
| `control/freqresp_mimo` | `M` | `6st,Nw=128` | 0.445 ms | — | — | 0.774 ms | — |
| `control/freqresp_mimo` | `L` | `6st,Nw=1024` | 3.80 ms | — | — | 1.68 ms | — |
| `control/lsim_state_space` | `S` | `steps=128` | 0.015 ms | — | — | 3.76 ms | — |
| `control/lsim_state_space` | `M` | `steps=2048` | 0.122 ms | — | — | 2.65 ms | — |
| `control/lsim_state_space` | `L` | `steps=32768` | 1.91 ms | — | — | 8.40 ms | — |
| `image/imdilate_disk` | `S` | `32x32` | 0.038 ms | — | — | 0.160 ms | — |
| `image/imdilate_disk` | `M` | `256x256` | 2.51 ms | — | — | 0.198 ms | — |
| `image/imdilate_disk` | `L` | `1024x1024` | 40.52 ms | — | — | 3.18 ms | — |
| `image/imfilter_2d_conv` | `S` | `32x32` | 0.040 ms | 1.48 ms | — | 0.019 ms | **37.02x** |
| `image/imfilter_2d_conv` | `M` | `256x256` | 0.567 ms | 50.00 ms | — | 0.231 ms | **88.20x** |
| `image/imfilter_2d_conv` | `L` | `1024x1024` | 6.00 ms | 762.22 ms | — | 2.03 ms | **127.09x** |
| `image/imresize_bicubic` | `S` | `32x32->1.5x` | 0.085 ms | 0.202 ms | — | 0.765 ms | **2.39x** |
| `image/imresize_bicubic` | `M` | `192x192->1.5x` | 2.75 ms | 2.59 ms | — | 0.755 ms | **0.94x** |
| `image/imresize_bicubic` | `L` | `640x640->1.5x` | 46.59 ms | 14.22 ms | — | 6.34 ms | **0.31x** |
| `image/medfilt2_3x3` | `S` | `32x32` | 0.094 ms | — | — | 0.537 ms | — |
| `image/medfilt2_3x3` | `M` | `192x192` | 3.88 ms | — | — | 0.590 ms | — |
| `image/medfilt2_3x3` | `L` | `768x768` | 31.47 ms | — | — | 5.26 ms | — |
| `optim/lsqnonlin_gauss` | `S` | `m=32,p=3` | 0.233 ms | 45.65 ms | — | 4.19 ms | **196.23x** |
| `optim/lsqnonlin_gauss` | `M` | `m=256,p=3` | 0.273 ms | 113.30 ms | — | 5.24 ms | **414.48x** |
| `optim/lsqnonlin_gauss` | `L` | `m=2048,p=3` | 0.615 ms | 580.22 ms | — | 8.24 ms | **943.35x** |
| `optim/quadprog_convex` | `S` | `n=8` | 0.328 ms | 0.630 ms | — | 0.577 ms | **1.92x** |
| `optim/quadprog_convex` | `M` | `n=32` | 1.59 ms | 3.66 ms | — | 0.504 ms | **2.30x** |
| `optim/quadprog_convex` | `L` | `n=96` | 8.40 ms | 26.11 ms | — | 0.733 ms | **3.11x** |
| `signal/filtfilt_sos` | `S` | `N=256` | 0.013 ms | — | — | 0.497 ms | — |
| `signal/filtfilt_sos` | `M` | `N=8192` | 0.292 ms | — | — | 0.438 ms | — |
| `signal/filtfilt_sos` | `L` | `N=131072` | 3.65 ms | — | — | 9.84 ms | — |
| `signal/pwelch_psd` | `S` | `N=512,W=64` | 2.85 us | 0.055 ms | — | 1.24 ms | **19.32x** |
| `signal/pwelch_psd` | `M` | `N=16384,W=256` | 0.078 ms | 0.289 ms | — | 8.25 ms | **3.70x** |
| `signal/pwelch_psd` | `L` | `N=262144,W=1024` | 1.58 ms | 4.55 ms | — | 29.13 ms | **2.88x** |
| `signal/resample_polyphase` | `S` | `N=256,3/4` | 0.018 ms | 0.274 ms | — | 0.913 ms | **15.02x** |
| `signal/resample_polyphase` | `M` | `N=8192,3/4` | 0.189 ms | 3.62 ms | — | 0.719 ms | **19.21x** |
| `signal/resample_polyphase` | `L` | `N=131072,3/4` | 2.75 ms | 17.75 ms | — | 2.08 ms | **6.45x** |
| `signal/xcorr_1d` | `S` | `N=256` | 5.45 us | — | — | 0.075 ms | — |
| `signal/xcorr_1d` | `M` | `N=4096` | 0.078 ms | — | — | 0.341 ms | — |
| `signal/xcorr_1d` | `L` | `N=65536` | 1.20 ms | — | — | 8.13 ms | — |
| `stats/normcdf_eval` | `S` | `N=256` | 6.07 us | 0.060 ms | — | 0.062 ms | **9.82x** |
| `stats/normcdf_eval` | `M` | `N=16384` | 0.188 ms | 0.559 ms | — | 0.122 ms | **2.97x** |
| `stats/normcdf_eval` | `L` | `N=524288` | 1.48 ms | 17.56 ms | — | 6.48 ms | **11.84x** |
| `stats/pca_svd` | `S` | `32x8` | 0.014 ms | 0.422 ms | — | 0.119 ms | **31.07x** |
| `stats/pca_svd` | `M` | `256x24` | 0.291 ms | 0.767 ms | — | 0.771 ms | **2.64x** |
| `stats/pca_svd` | `L` | `2048x48` | 9.37 ms | 11.57 ms | — | 2.32 ms | **1.24x** |
| `stats/pdist_euclidean` | `S` | `32x8` | 0.031 ms | 0.163 ms | — | 7.23 us | **5.34x** |
| `stats/pdist_euclidean` | `M` | `192x16` | 1.72 ms | 8.32 ms | — | 0.034 ms | **4.83x** |
| `stats/pdist_euclidean` | `L` | `768x24` | 34.14 ms | 192.52 ms | — | 1.49 ms | **5.64x** |
| `stats/prctile_quantiles` | `S` | `32x16` | 5.14 us | 0.104 ms | — | 0.025 ms | **20.28x** |
| `stats/prctile_quantiles` | `M` | `256x64` | 0.755 ms | 1.49 ms | — | 0.104 ms | **1.97x** |
| `stats/prctile_quantiles` | `L` | `2048x128` | 16.74 ms | 23.98 ms | — | 2.46 ms | **1.43x** |
| `wavelet/modwt_1d` | `S` | `N=256,L=4` | 0.017 ms | — | — | 0.674 ms | — |
| `wavelet/modwt_1d` | `M` | `N=4096,L=4` | 0.239 ms | — | — | 1.10 ms | — |
| `wavelet/modwt_1d` | `L` | `N=65536,L=4` | 4.32 ms | — | — | 25.90 ms | — |
| `wavelet/wavedec2_2d` | `S` | `32x32,L=3` | 0.065 ms | — | — | 0.732 ms | — |
| `wavelet/wavedec2_2d` | `M` | `256x256,L=3` | 2.72 ms | — | — | 2.69 ms | — |
| `wavelet/wavedec2_2d` | `L` | `1024x1024,L=3` | 53.83 ms | — | — | 82.25 ms | — |
| `wavelet/wavedec_waverec_1d` | `S` | `N=256,L=4` | 0.029 ms | — | — | 0.862 ms | — |
| `wavelet/wavedec_waverec_1d` | `M` | `N=8192,L=4` | 0.561 ms | — | — | 1.70 ms | — |
| `wavelet/wavedec_waverec_1d` | `L` | `N=131072,L=4` | 10.14 ms | — | — | 14.24 ms | — |

