# Pillar 3: Atomic Micro-Benchmarks (`S / M / L`)

Evaluates `core_perf.m` (42 operations × 3 size tiers = 126 pts) and `toolbox_perf.m` (27 operations × 3 size tiers = 81 pts).
Ratios compare `numkit` vs `runmat-cpu` (`> 1.00x` means NumKit is faster) and each engine vs local MATLAB R2025b.

## Suite: `core` (expected 42 ops)

| Engine | Ops Completed | Points Completed | Wall Time (s) |
|---|---:|---:|---:|
| `numkit` | 42 / 42 | 126 | 7.3 |
| `runmat-cpu` | 35 / 42 | 105 | 339.19 |
| `matlab` | 42 / 42 | 126 | 10.41 |
| `matlab_baseline` | 42 / 42 | 126 | 10.08 |

### Geometric Mean Speedup (`core`)

| Comparison | Tier `S` | Tier `M` | Tier `L` | Overall |
|---|---:|---:|---:|---:|
| `numkit` vs `runmat-cpu` (>1x = NumKit faster) | **69.66x** | **25.12x** | **20.05x** | **32.74x** |
| `numkit` vs `matlab` (>1x = NumKit faster) | **0.47x** | **0.49x** | **0.45x** | **0.47x** |
| `runmat-cpu` vs `matlab` (>1x = RunMat faster) | **0.01x** | **0.02x** | **0.02x** | **0.02x** |

### Category Geomean (`numkit` / `runmat-cpu`, >1x = NumKit faster)

| Category | Tier `S` | Tier `M` | Tier `L` |
|---|---:|---:|---:|
| `data_text` | 29.83x | 6.99x | 5.61x |
| `ewise_math` | 200.89x | 40.65x | 15.46x |
| `indexing_mem` | 100.31x | 45.28x | 23.95x |
| `linalg_dense` | 41.61x | 13.99x | 11.88x |
| `oop_containers` | 385.03x | 339.44x | 332.61x |
| `sparse_fft_ode_str` | 36.78x | 20.06x | 39.21x |
| `vm_loops` | 176.75x | 201.96x | 205.11x |

### Per-Operation Results (Median Time)

| Operation | Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` | `numkit` vs `runmat-cpu` |
|---|---|---|---:|---:|---:|---:|---:|
| `data_text/accumarray_sum` | `S` | `N=256` | 5.25 us | 0.095 ms | — | 0.60 us | **18.13x** |
| `data_text/accumarray_sum` | `M` | `N=16384` | 0.018 ms | 1.58 ms | — | 0.018 ms | **87.45x** |
| `data_text/accumarray_sum` | `L` | `N=262144` | 0.140 ms | 30.25 ms | — | 0.353 ms | **215.84x** |
| `data_text/interp1_linear` | `S` | `Q=128` | 4.45 us | 0.092 ms | — | 6.11 us | **20.57x** |
| `data_text/interp1_linear` | `M` | `Q=4096` | 0.013 ms | 0.194 ms | — | 0.030 ms | **15.05x** |
| `data_text/interp1_linear` | `L` | `Q=65536` | 0.131 ms | 1.85 ms | — | 0.089 ms | **14.19x** |
| `data_text/ismember_1d` | `S` | `N=128` | 5.80 us | 0.065 ms | — | 2.23 us | **11.23x** |
| `data_text/ismember_1d` | `M` | `N=8192` | 0.116 ms | 0.390 ms | — | 0.060 ms | **3.37x** |
| `data_text/ismember_1d` | `L` | `N=131072` | 3.05 ms | 7.31 ms | — | 0.878 ms | **2.40x** |
| `data_text/sort_1d` | `S` | `N=128` | 0.81 us | 0.081 ms | — | 0.59 us | **99.40x** |
| `data_text/sort_1d` | `M` | `N=8192` | 0.313 ms | 0.561 ms | — | 0.128 ms | **1.79x** |
| `data_text/sort_1d` | `L` | `N=131072` | 7.57 ms | 8.96 ms | — | 1.87 ms | **1.18x** |
| `data_text/sortrows_2d` | `S` | `128x2` | 7.45 us | 0.145 ms | — | 2.39 us | **19.51x** |
| `data_text/sortrows_2d` | `M` | `8192x2` | 0.693 ms | 2.41 ms | — | 0.304 ms | **3.48x** |
| `data_text/sortrows_2d` | `L` | `131072x2` | 15.97 ms | 34.68 ms | — | 4.85 ms | **2.17x** |
| `data_text/unique_1d` | `S` | `N=128` | 0.79 us | 0.069 ms | — | 2.11 us | **86.78x** |
| `data_text/unique_1d` | `M` | `N=8192` | 0.272 ms | 1.15 ms | — | 0.090 ms | **4.23x** |
| `data_text/unique_1d` | `L` | `N=131072` | 6.31 ms | 10.44 ms | — | 2.02 ms | **1.66x** |
| `ewise_math/broadcast_2d` | `S` | `16x16` | 3.20 us | 0.069 ms | — | 0.28 us | **21.55x** |
| `ewise_math/broadcast_2d` | `M` | `192x192` | 0.033 ms | 0.547 ms | — | 7.61 us | **16.66x** |
| `ewise_math/broadcast_2d` | `L` | `1024x1024` | 0.283 ms | 17.55 ms | — | 0.093 ms | **62.06x** |
| `ewise_math/conv_1d` | `S` | `N=128,K=16` | 4.65 us | 0.088 ms | — | 0.94 us | **18.85x** |
| `ewise_math/conv_1d` | `M` | `N=4096,K=64` | 0.099 ms | 0.567 ms | — | 0.022 ms | **5.70x** |
| `ewise_math/conv_1d` | `L` | `N=65536,K=128` | 2.65 ms | 12.14 ms | — | 0.103 ms | **4.58x** |
| `ewise_math/ewise_complex_arith` | `S` | `16x16` | 0.23 us | 0.110 ms | — | 2.56 us | **474.81x** |
| `ewise_math/ewise_complex_arith` | `M` | `160x160` | 0.027 ms | 5.68 ms | — | 0.018 ms | **212.55x** |
| `ewise_math/ewise_complex_arith` | `L` | `896x896` | 5.65 ms | 17.48 ms | — | 0.619 ms | **3.10x** |
| `ewise_math/ewise_real_fused` | `S` | `16x16` | 0.06 us | 1.02 ms | — | 0.08 us | **16500.53x** |
| `ewise_math/ewise_real_fused` | `M` | `160x160` | 5.10 us | 2.20 ms | — | 9.23 us | **431.01x** |
| `ewise_math/ewise_real_fused` | `L` | `1024x1024` | 1.03 ms | 48.94 ms | — | 0.161 ms | **47.38x** |
| `ewise_math/reduce_sum_max` | `S` | `16x16` | 0.14 us | 0.082 ms | — | 0.49 us | **606.03x** |
| `ewise_math/reduce_sum_max` | `M` | `192x192` | 0.027 ms | 0.716 ms | — | 0.016 ms | **26.91x** |
| `ewise_math/reduce_sum_max` | `L` | `1024x1024` | 3.20 ms | 17.36 ms | — | 0.122 ms | **5.42x** |
| `ewise_math/transcendental_sin_exp` | `S` | `16x16` | 5.40 us | 0.184 ms | — | 3.50 us | **34.06x** |
| `ewise_math/transcendental_sin_exp` | `M` | `160x160` | 0.088 ms | 1.70 ms | — | 0.049 ms | **19.25x** |
| `ewise_math/transcendental_sin_exp` | `L` | `896x896` | 0.586 ms | 35.38 ms | — | 3.01 ms | **60.33x** |
| `indexing_mem/linear_gather_scatter` | `S` | `N=256` | 6.40 us | 0.148 ms | — | 1.42 us | **23.18x** |
| `indexing_mem/linear_gather_scatter` | `M` | `N=16384` | 0.049 ms | 1.97 ms | — | 0.057 ms | **40.11x** |
| `indexing_mem/linear_gather_scatter` | `L` | `N=524288` | 3.52 ms | 55.84 ms | — | 6.69 ms | **15.85x** |
| `indexing_mem/logical_mask_index` | `S` | `24x24` | 0.95 us | 0.155 ms | — | 1.52 us | **163.01x** |
| `indexing_mem/logical_mask_index` | `M` | `192x192` | 0.071 ms | 3.04 ms | — | 0.085 ms | **42.77x** |
| `indexing_mem/logical_mask_index` | `L` | `896x896` | 6.73 ms | 50.15 ms | — | 6.42 ms | **7.45x** |
| `indexing_mem/permute_3d` | `S` | `16x16x16` | 0.034 ms | 0.080 ms | — | 1.51 us | **2.35x** |
| `indexing_mem/permute_3d` | `M` | `64x64x64` | 3.16 ms | 3.91 ms | — | 1.04 ms | **1.24x** |
| `indexing_mem/permute_3d` | `L` | `160x160x160` | 55.23 ms | 53.84 ms | — | 6.73 ms | **0.97x** |
| `indexing_mem/slice2d_axpy` | `S` | `24x24` | 6.40 us | 3.30 ms | — | 0.81 us | **515.26x** |
| `indexing_mem/slice2d_axpy` | `M` | `160x160` | 0.020 ms | 127.44 ms | — | 0.015 ms | **6284.72x** |
| `indexing_mem/slice2d_axpy` | `L` | `640x640` | 0.398 ms | 4.36 s | — | 1.37 ms | **10935.47x** |
| `indexing_mem/transpose_2d` | `S` | `32x32` | 0.18 us | 0.390 ms | — | 0.22 us | **2215.15x** |
| `indexing_mem/transpose_2d` | `M` | `256x256` | 0.068 ms | 0.964 ms | — | 0.020 ms | **14.25x** |
| `indexing_mem/transpose_2d` | `L` | `1024x1024` | 4.12 ms | 25.79 ms | — | 1.69 ms | **6.26x** |
| `linalg_dense/backslash_dense` | `S` | `16x16` | 4.10 us | 0.068 ms | — | 2.24 us | **16.68x** |
| `linalg_dense/backslash_dense` | `M` | `128x128` | 0.046 ms | 1.64 ms | — | 0.123 ms | **35.55x** |
| `linalg_dense/backslash_dense` | `L` | `512x512` | 2.10 ms | 218.21 ms | — | 4.77 ms | **103.69x** |
| `linalg_dense/chol_factor` | `S` | `16x16` | 3.50 us | 0.112 ms | — | 0.43 us | **31.91x** |
| `linalg_dense/chol_factor` | `M` | `128x128` | 0.039 ms | 1.23 ms | — | 0.051 ms | **32.01x** |
| `linalg_dense/chol_factor` | `L` | `512x512` | 1.61 ms | 47.82 ms | — | 1.33 ms | **29.65x** |
| `linalg_dense/eig_sym_values` | `S` | `16x16` | 0.010 ms | 1.12 ms | — | 5.42 us | **108.21x** (!) |
| `linalg_dense/eig_sym_values` | `M` | `96x96` | 0.207 ms | 5.43 ms | — | 0.152 ms | **26.26x** (!) |
| `linalg_dense/eig_sym_values` | `L` | `256x256` | 2.50 ms | 46.64 ms | — | 2.68 ms | **18.69x** (!) |
| `linalg_dense/gemm_complex` | `S` | `16x16` | 2.30 us | 0.882 ms | — | 0.78 us | **383.21x** |
| `linalg_dense/gemm_complex` | `M` | `128x128` | 2.08 ms | 5.99 ms | — | 0.063 ms | **2.89x** |
| `linalg_dense/gemm_complex` | `L` | `384x384` | 71.42 ms | 131.87 ms | — | 2.11 ms | **1.85x** |
| `linalg_dense/gemm_real` | `S` | `16x16` | 1.16 us | 0.043 ms | — | 0.23 us | **36.71x** |
| `linalg_dense/gemm_real` | `M` | `128x128` | 0.995 ms | 3.52 ms | — | 0.023 ms | **3.54x** |
| `linalg_dense/gemm_real` | `L` | `512x512` | 102.22 ms | 146.29 ms | — | 1.61 ms | **1.43x** |
| `linalg_dense/lu_factor` | `S` | `16x16` | 5.10 us | 0.063 ms | — | 1.07 us | **12.44x** |
| `linalg_dense/lu_factor` | `M` | `128x128` | 0.049 ms | 0.925 ms | — | 0.059 ms | **19.05x** |
| `linalg_dense/lu_factor` | `L` | `384x384` | 1.25 ms | 31.73 ms | — | 1.45 ms | **25.31x** |
| `linalg_dense/qr_factor` | `S` | `16x16` | 5.65 us | 0.575 ms | — | 0.014 ms | **101.84x** |
| `linalg_dense/qr_factor` | `M` | `112x112` | 0.158 ms | 3.73 ms | — | 0.345 ms | **23.65x** |
| `linalg_dense/qr_factor` | `L` | `320x320` | 3.21 ms | 44.96 ms | — | 1.65 ms | **14.03x** |
| `linalg_dense/svd_values` | `S` | `16x16` | 7.93 us | 0.181 ms | — | 0.030 ms | **22.78x** |
| `linalg_dense/svd_values` | `M` | `80x80` | 0.091 ms | 1.82 ms | — | 0.229 ms | **20.00x** |
| `linalg_dense/svd_values` | `L` | `224x224` | 1.35 ms | 15.58 ms | — | 1.85 ms | **11.57x** |
| `oop_containers/cell_brace_rw` | `S` | `ops=64` | 0.010 ms | 9.98 ms | — | 8.67 us | **968.21x** |
| `oop_containers/cell_brace_rw` | `M` | `ops=512` | 0.101 ms | 66.74 ms | — | 0.057 ms | **661.96x** |
| `oop_containers/cell_brace_rw` | `L` | `ops=4096` | 0.824 ms | 504.16 ms | — | 0.450 ms | **612.20x** |
| `oop_containers/classdef_handle_method` | `S` | `calls=100` | 0.134 ms | — | — | 3.50 us | — |
| `oop_containers/classdef_handle_method` | `M` | `calls=1000` | 1.46 ms | — | — | 0.024 ms | — |
| `oop_containers/classdef_handle_method` | `L` | `calls=8000` | 11.09 ms | — | — | 0.230 ms | — |
| `oop_containers/classdef_value_method` | `S` | `calls=100` | 0.167 ms | — | — | 3.70 us | — |
| `oop_containers/classdef_value_method` | `M` | `calls=1000` | 1.92 ms | — | — | 0.025 ms | — |
| `oop_containers/classdef_value_method` | `L` | `calls=8000` | 15.93 ms | — | — | 0.234 ms | — |
| `oop_containers/feval_indirect` | `S` | `calls=200` | 0.286 ms | — | — | 1.88 us | — |
| `oop_containers/feval_indirect` | `M` | `calls=2000` | 2.79 ms | — | — | 0.018 ms | — |
| `oop_containers/feval_indirect` | `L` | `calls=16000` | 22.30 ms | — | — | 0.147 ms | — |
| `oop_containers/struct_field_rw` | `S` | `ops=64` | 0.020 ms | 3.04 ms | — | 0.012 ms | **153.11x** |
| `oop_containers/struct_field_rw` | `M` | `ops=512` | 0.113 ms | 19.64 ms | — | 0.077 ms | **174.06x** |
| `oop_containers/struct_field_rw` | `L` | `ops=4096` | 0.837 ms | 151.28 ms | — | 0.651 ms | **180.71x** |
| `sparse_fft_ode_str/fft2_2d_real` | `S` | `16x16` | 5.00 us | 0.057 ms | — | 1.26 us | **11.48x** |
| `sparse_fft_ode_str/fft2_2d_real` | `M` | `128x128` | 0.044 ms | 0.215 ms | — | 0.073 ms | **4.89x** |
| `sparse_fft_ode_str/fft2_2d_real` | `L` | `512x512` | 0.306 ms | 11.96 ms | — | 1.82 ms | **39.05x** |
| `sparse_fft_ode_str/fft_1d_complex` | `S` | `N=256` | 4.40 us | 0.075 ms | — | 0.58 us | **17.04x** |
| `sparse_fft_ode_str/fft_1d_complex` | `M` | `N=16384` | 0.041 ms | 0.301 ms | — | 0.051 ms | **7.38x** |
| `sparse_fft_ode_str/fft_1d_complex` | `L` | `N=262144` | 0.280 ms | 10.84 ms | — | 1.41 ms | **38.64x** |
| `sparse_fft_ode_str/ode45_integrate` | `S` | `T=2` | 0.247 ms | 79.42 ms | — | 1.36 ms | **321.07x** |
| `sparse_fft_ode_str/ode45_integrate` | `M` | `T=16` | 1.71 ms | 563.50 ms | — | 0.266 ms | **330.35x** |
| `sparse_fft_ode_str/ode45_integrate` | `L` | `T=80` | 8.01 ms | 2.79 s | — | 1.26 ms | **348.32x** |
| `sparse_fft_ode_str/sparse_backslash` | `S` | `64x64` | 0.014 ms | 0.314 ms | — | 0.012 ms | **21.86x** |
| `sparse_fft_ode_str/sparse_backslash` | `M` | `576x576` | 0.333 ms | 5.99 ms | — | 0.200 ms | **17.99x** |
| `sparse_fft_ode_str/sparse_backslash` | `L` | `2704x2704` | 1.61 ms | 52.66 ms | — | 1.14 ms | **32.75x** |
| `sparse_fft_ode_str/sparse_spmv` | `S` | `64x64` | 0.54 us | 0.088 ms | — | 0.23 us | **164.34x** |
| `sparse_fft_ode_str/sparse_spmv` | `M` | `1024x1024` | 4.02 us | 0.299 ms | — | 2.40 us | **74.53x** |
| `sparse_fft_ode_str/sparse_spmv` | `L` | `6400x6400` | 0.023 ms | 1.46 ms | — | 0.015 ms | **62.25x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `S` | `items=16` | 0.015 ms | 0.163 ms | — | 0.011 ms | **10.97x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `M` | `items=128` | 0.077 ms | 0.314 ms | — | 0.049 ms | **4.07x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `L` | `items=1024` | 0.572 ms | 1.94 ms | — | 0.354 ms | **3.39x** |
| `vm_loops/anon_closure_call` | `S` | `calls=200` | 0.076 ms | — | — | 4.90 us | — |
| `vm_loops/anon_closure_call` | `M` | `calls=2000` | 0.762 ms | — | — | 0.048 ms | — |
| `vm_loops/anon_closure_call` | `L` | `calls=20000` | 7.52 ms | — | — | 0.474 ms | — |
| `vm_loops/cow_inplace_mutation` | `S` | `N=256,K=64` | 0.25 us | — | — | 0.12 us | — |
| `vm_loops/cow_inplace_mutation` | `M` | `N=32768,K=512` | 6.47 us | — | — | 5.69 us | — |
| `vm_loops/cow_inplace_mutation` | `L` | `N=524288,K=2048` | 0.178 ms | — | — | 1.19 ms | — |
| `vm_loops/horzcat_append` | `S` | `len=64` | 0.05 us | 0.990 ms | — | 0.014 ms | **22007.62x** (!) |
| `vm_loops/horzcat_append` | `M` | `len=512` | 0.31 us | 7.42 ms | — | 0.108 ms | **23780.45x** (!) |
| `vm_loops/horzcat_append` | `L` | `len=4096` | 2.28 us | 54.71 ms | — | 0.755 ms | **24028.15x** (!) |
| `vm_loops/local_fn_call` | `S` | `calls=200` | 0.24 us | — | — | 1.49 us | — |
| `vm_loops/local_fn_call` | `M` | `calls=2000` | 2.64 us | — | — | 0.015 ms | — |
| `vm_loops/local_fn_call` | `L` | `calls=20000` | 0.026 ms | — | — | 0.145 ms | — |
| `vm_loops/scalar_loop` | `S` | `N=500` | 0.042 ms | 7.46 ms | — | 4.30 us | **176.75x** |
| `vm_loops/scalar_loop` | `M` | `N=10000` | 0.662 ms | 133.69 ms | — | 0.153 ms | **201.96x** |
| `vm_loops/scalar_loop` | `L` | `N=200000` | 12.84 ms | 2.63 s | — | 4.00 ms | **205.11x** |
| `vm_loops/stencil_2d` | `S` | `16x16` | 0.045 ms | — | — | 4.50 us | — |
| `vm_loops/stencil_2d` | `M` | `64x64` | 0.506 ms | — | — | 0.027 ms | — |
| `vm_loops/stencil_2d` | `L` | `192x192` | 4.13 ms | — | — | 0.257 ms | — |

## Suite: `toolboxes` (expected 27 ops)

| Engine | Ops Completed | Points Completed | Wall Time (s) |
|---|---:|---:|---:|
| `numkit` | 27 / 27 | 81 | 6.9 |
| `runmat-cpu` | 10 / 27 | 30 | 364.43 |
| `matlab` | 27 / 27 | 81 | 20.94 |
| `matlab_baseline` | 27 / 27 | 81 | 14.941 |

### Geometric Mean Speedup (`toolboxes`)

| Comparison | Tier `S` | Tier `M` | Tier `L` | Overall |
|---|---:|---:|---:|---:|
| `numkit` vs `runmat-cpu` (>1x = NumKit faster) | **19.41x** | **10.11x** | **8.77x** | **11.98x** |
| `numkit` vs `matlab` (>1x = NumKit faster) | **20.36x** | **2.33x** | **1.59x** | **4.23x** |
| `runmat-cpu` vs `matlab` (>1x = RunMat faster) | **0.50x** | **0.14x** | **0.09x** | **0.18x** |

### Category Geomean (`numkit` / `runmat-cpu`, >1x = NumKit faster)

| Category | Tier `S` | Tier `M` | Tier `L` |
|---|---:|---:|---:|
| `audio` | — | — | — |
| `cas` | — | — | — |
| `comm` | — | — | — |
| `control` | — | — | — |
| `image` | 10.93x | 10.35x | 8.43x |
| `optim` | 17.99x | 25.70x | 33.94x |
| `signal` | 23.68x | 14.35x | 7.82x |
| `stats` | 24.32x | 5.26x | 4.81x |
| `wavelet` | — | — | — |

### Per-Operation Results (Median Time)

| Operation | Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` | `numkit` vs `runmat-cpu` |
|---|---|---|---:|---:|---:|---:|---:|
| `audio/mel_spectrogram` | `S` | `N=2048` | 0.066 ms | — | — | 1.08 ms | — |
| `audio/mel_spectrogram` | `M` | `N=16384` | 0.183 ms | — | — | 1.03 ms | — |
| `audio/mel_spectrogram` | `L` | `N=131072` | 1.13 ms | — | — | 6.29 ms | — |
| `audio/mfcc_extract` | `S` | `N=2048` | 0.048 ms | — | — | 0.579 ms | — |
| `audio/mfcc_extract` | `M` | `N=16384` | 0.237 ms | — | — | 0.705 ms | — |
| `audio/mfcc_extract` | `L` | `N=131072` | 1.82 ms | — | — | 4.94 ms | — |
| `cas/sym_jacobian_eval` | `S` | `dim=3` | 0.093 ms | — | — | 8.31 ms | — |
| `cas/sym_jacobian_eval` | `M` | `dim=6` | 0.240 ms | — | — | 10.40 ms | — |
| `cas/sym_jacobian_eval` | `L` | `dim=12` | 0.756 ms | — | — | 43.45 ms | — |
| `cas/sym_poly_expand_diff` | `S` | `deg=4` | 0.069 ms | — | — | 6.28 ms | — |
| `cas/sym_poly_expand_diff` | `M` | `deg=10` | 0.304 ms | — | — | 5.31 ms | — |
| `cas/sym_poly_expand_diff` | `L` | `deg=20` | 1.12 ms | — | — | 5.23 ms | — |
| `comm/conv_viterbi_k7` | `S` | `bits=64` | 0.037 ms | — | — | 0.456 ms | — |
| `comm/conv_viterbi_k7` | `M` | `bits=1024` | 0.728 ms | — | — | 0.831 ms | — |
| `comm/conv_viterbi_k7` | `L` | `bits=8192` | 4.79 ms | — | — | 6.07 ms | — |
| `comm/ofdm_mod_demod` | `S` | `64fft,4sym` | 6.59 us | — | — | 0.257 ms | — |
| `comm/ofdm_mod_demod` | `M` | `64fft,64sym` | 0.049 ms | — | — | 0.282 ms | — |
| `comm/ofdm_mod_demod` | `L` | `64fft,512sym` | 0.365 ms | — | — | 0.725 ms | — |
| `comm/qam16_mod_demod` | `S` | `bits=256` | 8.50 us | — | — | 0.628 ms | — |
| `comm/qam16_mod_demod` | `M` | `bits=16384` | 0.373 ms | — | — | 1.08 ms | — |
| `comm/qam16_mod_demod` | `L` | `bits=262144` | 3.42 ms | — | — | 8.72 ms | — |
| `control/care_lqr_solve` | `S` | `n=4,m=2` | 0.014 ms | — | — | 0.842 ms | — |
| `control/care_lqr_solve` | `M` | `n=16,m=2` | 1.40 ms | — | — | 2.32 ms | — |
| `control/care_lqr_solve` | `L` | `n=48,m=2` | 2.22 ms | — | — | 10.27 ms | — |
| `control/freqresp_mimo` | `S` | `6st,Nw=16` | 0.033 ms | — | — | 0.685 ms | — |
| `control/freqresp_mimo` | `M` | `6st,Nw=128` | 0.246 ms | — | — | 0.774 ms | — |
| `control/freqresp_mimo` | `L` | `6st,Nw=1024` | 2.22 ms | — | — | 1.68 ms | — |
| `control/lsim_state_space` | `S` | `steps=128` | 7.45 us | — | — | 3.76 ms | — |
| `control/lsim_state_space` | `M` | `steps=2048` | 0.065 ms | — | — | 2.65 ms | — |
| `control/lsim_state_space` | `L` | `steps=32768` | 1.07 ms | — | — | 8.40 ms | — |
| `image/imdilate_disk` | `S` | `32x32` | 0.039 ms | — | — | 0.160 ms | — |
| `image/imdilate_disk` | `M` | `256x256` | 2.55 ms | — | — | 0.198 ms | — |
| `image/imdilate_disk` | `L` | `1024x1024` | 41.66 ms | — | — | 3.18 ms | — |
| `image/imfilter_2d_conv` | `S` | `32x32` | 0.040 ms | 1.48 ms | — | 0.019 ms | **37.17x** |
| `image/imfilter_2d_conv` | `M` | `256x256` | 0.563 ms | 50.00 ms | — | 0.231 ms | **88.82x** |
| `image/imfilter_2d_conv` | `L` | `1024x1024` | 6.00 ms | 762.22 ms | — | 2.03 ms | **127.10x** |
| `image/imresize_bicubic` | `S` | `32x32->1.5x` | 0.063 ms | 0.202 ms | — | 0.765 ms | **3.22x** |
| `image/imresize_bicubic` | `M` | `192x192->1.5x` | 2.15 ms | 2.59 ms | — | 0.755 ms | **1.21x** |
| `image/imresize_bicubic` | `L` | `640x640->1.5x` | 25.42 ms | 14.22 ms | — | 6.34 ms | **0.56x** |
| `image/medfilt2_3x3` | `S` | `32x32` | 0.101 ms | — | — | 0.537 ms | — |
| `image/medfilt2_3x3` | `M` | `192x192` | 3.89 ms | — | — | 0.590 ms | — |
| `image/medfilt2_3x3` | `L` | `768x768` | 35.58 ms | — | — | 5.26 ms | — |
| `optim/lsqnonlin_gauss` | `S` | `m=32,p=3` | 0.256 ms | 45.65 ms | — | 4.19 ms | **178.47x** |
| `optim/lsqnonlin_gauss` | `M` | `m=256,p=3` | 0.309 ms | 113.30 ms | — | 5.24 ms | **366.89x** |
| `optim/lsqnonlin_gauss` | `L` | `m=2048,p=3` | 1.14 ms | 580.22 ms | — | 8.24 ms | **506.96x** |
| `optim/quadprog_convex` | `S` | `n=8` | 0.347 ms | 0.630 ms | — | 0.577 ms | **1.81x** |
| `optim/quadprog_convex` | `M` | `n=32` | 2.03 ms | 3.66 ms | — | 0.504 ms | **1.80x** |
| `optim/quadprog_convex` | `L` | `n=96` | 11.49 ms | 26.11 ms | — | 0.733 ms | **2.27x** |
| `signal/filtfilt_sos` | `S` | `N=256` | 0.011 ms | — | — | 0.497 ms | — |
| `signal/filtfilt_sos` | `M` | `N=8192` | 0.203 ms | — | — | 0.438 ms | — |
| `signal/filtfilt_sos` | `L` | `N=131072` | 3.52 ms | — | — | 9.84 ms | — |
| `signal/pwelch_psd` | `S` | `N=512,W=64` | 2.79 us | 0.055 ms | — | 1.24 ms | **19.74x** |
| `signal/pwelch_psd` | `M` | `N=16384,W=256` | 0.051 ms | 0.289 ms | — | 8.25 ms | **5.65x** |
| `signal/pwelch_psd` | `L` | `N=262144,W=1024` | 0.864 ms | 4.55 ms | — | 29.13 ms | **5.26x** |
| `signal/resample_polyphase` | `S` | `N=256,3/4` | 9.64 us | 0.274 ms | — | 0.913 ms | **28.41x** |
| `signal/resample_polyphase` | `M` | `N=8192,3/4` | 0.099 ms | 3.62 ms | — | 0.719 ms | **36.45x** |
| `signal/resample_polyphase` | `L` | `N=131072,3/4` | 1.53 ms | 17.75 ms | — | 2.08 ms | **11.61x** |
| `signal/xcorr_1d` | `S` | `N=256` | 3.05 us | — | — | 0.075 ms | — |
| `signal/xcorr_1d` | `M` | `N=4096` | 0.052 ms | — | — | 0.341 ms | — |
| `signal/xcorr_1d` | `L` | `N=65536` | 1.08 ms | — | — | 8.13 ms | — |
| `stats/normcdf_eval` | `S` | `N=256` | 3.32 us | 0.060 ms | — | 0.062 ms | **17.94x** |
| `stats/normcdf_eval` | `M` | `N=16384` | 0.097 ms | 0.559 ms | — | 0.122 ms | **5.76x** |
| `stats/normcdf_eval` | `L` | `N=524288` | 1.21 ms | 17.56 ms | — | 6.48 ms | **14.48x** |
| `stats/pca_svd` | `S` | `32x8` | 6.98 us | 0.422 ms | — | 0.119 ms | **60.48x** |
| `stats/pca_svd` | `M` | `256x24` | 0.182 ms | 0.767 ms | — | 0.771 ms | **4.21x** |
| `stats/pca_svd` | `L` | `2048x48` | 6.61 ms | 11.57 ms | — | 2.32 ms | **1.75x** |
| `stats/pdist_euclidean` | `S` | `32x8` | 0.018 ms | 0.163 ms | — | 7.23 us | **8.97x** |
| `stats/pdist_euclidean` | `M` | `192x16` | 1.03 ms | 8.32 ms | — | 0.034 ms | **8.11x** |
| `stats/pdist_euclidean` | `L` | `768x24` | 25.15 ms | 192.52 ms | — | 1.49 ms | **7.66x** |
| `stats/prctile_quantiles` | `S` | `32x16` | 2.90 us | 0.104 ms | — | 0.025 ms | **35.98x** |
| `stats/prctile_quantiles` | `M` | `256x64` | 0.382 ms | 1.49 ms | — | 0.104 ms | **3.89x** |
| `stats/prctile_quantiles` | `L` | `2048x128` | 8.70 ms | 23.98 ms | — | 2.46 ms | **2.76x** |
| `wavelet/modwt_1d` | `S` | `N=256,L=4` | 9.83 us | — | — | 0.674 ms | — |
| `wavelet/modwt_1d` | `M` | `N=4096,L=4` | 0.147 ms | — | — | 1.10 ms | — |
| `wavelet/modwt_1d` | `L` | `N=65536,L=4` | 2.63 ms | — | — | 25.90 ms | — |
| `wavelet/wavedec2_2d` | `S` | `32x32,L=3` | 0.047 ms | — | — | 0.732 ms | — |
| `wavelet/wavedec2_2d` | `M` | `256x256,L=3` | 2.00 ms | — | — | 2.69 ms | — |
| `wavelet/wavedec2_2d` | `L` | `1024x1024,L=3` | 33.70 ms | — | — | 82.25 ms | — |
| `wavelet/wavedec_waverec_1d` | `S` | `N=256,L=4` | 0.027 ms | — | — | 0.862 ms | — |
| `wavelet/wavedec_waverec_1d` | `M` | `N=8192,L=4` | 0.605 ms | — | — | 1.70 ms | — |
| `wavelet/wavedec_waverec_1d` | `L` | `N=131072,L=4` | 11.08 ms | — | — | 14.24 ms | — |

