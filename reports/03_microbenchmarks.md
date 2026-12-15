# Pillar 3: Atomic Micro-Benchmarks (`S / M / L`)

Evaluates `core_perf.m` (42 operations × 3 size tiers = 126 pts) and `toolbox_perf.m` (27 operations × 3 size tiers = 81 pts).
Ratios compare `numkit` vs `runmat-cpu` (`> 1.00x` means NumKit is faster) and each engine vs local MATLAB R2025b.

## Suite: `core` (expected 42 ops)

| Engine | Ops Completed | Points Completed | Wall Time (s) |
|---|---:|---:|---:|
| `numkit` | 42 / 42 | 126 | 25.21 |
| `runmat-cpu` | 35 / 42 | 105 | 339.19 |
| `matlab` | 42 / 42 | 126 | 10.41 |
| `matlab_baseline` | 42 / 42 | 126 | 10.08 |

### Geometric Mean Speedup (`core`)

| Comparison | Tier `S` | Tier `M` | Tier `L` | Overall |
|---|---:|---:|---:|---:|
| `numkit` vs `runmat-cpu` (>1x = NumKit faster) | **91.00x** | **18.14x** | **23.41x** | **33.81x** |
| `numkit` vs `matlab` (>1x = NumKit faster) | **0.34x** | **0.20x** | **0.27x** | **0.27x** |
| `runmat-cpu` vs `matlab` (>1x = RunMat faster) | **0.01x** | **0.02x** | **0.02x** | **0.02x** |

### Category Geomean (`numkit` / `runmat-cpu`, >1x = NumKit faster)

| Category | Tier `S` | Tier `M` | Tier `L` |
|---|---:|---:|---:|
| `data_text` | 51.05x | 9.03x | 6.85x |
| `ewise_math` | 135.07x | 13.03x | 19.55x |
| `indexing_mem` | 183.33x | 68.26x | 114.27x |
| `linalg_dense` | 42.22x | 2.89x | 4.80x |
| `oop_containers` | 394.02x | 382.81x | 434.80x |
| `sparse_fft_ode_str` | 56.05x | 18.12x | 23.89x |
| `vm_loops` | 397.68x | 421.68x | 397.17x |

### Per-Operation Results (Median Time)

| Operation | Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` | `numkit` vs `runmat-cpu` |
|---|---|---|---:|---:|---:|---:|---:|
| `data_text/accumarray_sum` | `S` | `N=256` | 1.30 us | 0.095 ms | — | 0.60 us | **73.35x** |
| `data_text/accumarray_sum` | `M` | `N=16384` | 0.018 ms | 1.58 ms | — | 0.018 ms | **87.52x** |
| `data_text/accumarray_sum` | `L` | `N=262144` | 0.204 ms | 30.25 ms | — | 0.353 ms | **148.11x** |
| `data_text/interp1_linear` | `S` | `Q=128` | 1.03 us | 0.092 ms | — | 6.11 us | **88.68x** |
| `data_text/interp1_linear` | `M` | `Q=4096` | 0.013 ms | 0.194 ms | — | 0.030 ms | **15.21x** |
| `data_text/interp1_linear` | `L` | `Q=65536` | 0.172 ms | 1.85 ms | — | 0.089 ms | **10.76x** |
| `data_text/ismember_1d` | `S` | `N=128` | 1.78 us | 0.065 ms | — | 2.23 us | **36.58x** |
| `data_text/ismember_1d` | `M` | `N=8192` | 0.112 ms | 0.390 ms | — | 0.060 ms | **3.48x** |
| `data_text/ismember_1d` | `L` | `N=131072` | 3.04 ms | 7.31 ms | — | 0.878 ms | **2.40x** |
| `data_text/sort_1d` | `S` | `N=128` | 2.33 us | 0.081 ms | — | 0.59 us | **34.53x** |
| `data_text/sort_1d` | `M` | `N=8192` | 0.073 ms | 0.561 ms | — | 0.128 ms | **7.74x** |
| `data_text/sort_1d` | `L` | `N=131072` | 1.39 ms | 8.96 ms | — | 1.87 ms | **6.43x** |
| `data_text/sortrows_2d` | `S` | `128x2` | 3.12 us | 0.145 ms | — | 2.39 us | **46.52x** |
| `data_text/sortrows_2d` | `M` | `8192x2` | 0.676 ms | 2.41 ms | — | 0.304 ms | **3.56x** |
| `data_text/sortrows_2d` | `L` | `131072x2` | 15.46 ms | 34.68 ms | — | 4.85 ms | **2.24x** |
| `data_text/unique_1d` | `S` | `N=128` | 1.49 us | 0.069 ms | — | 2.11 us | **46.28x** |
| `data_text/unique_1d` | `M` | `N=8192` | 0.271 ms | 1.15 ms | — | 0.090 ms | **4.25x** |
| `data_text/unique_1d` | `L` | `N=131072` | 5.59 ms | 10.44 ms | — | 2.02 ms | **1.87x** |
| `ewise_math/broadcast_2d` | `S` | `16x16` | 0.61 us | 0.069 ms | — | 0.28 us | **112.33x** |
| `ewise_math/broadcast_2d` | `M` | `192x192` | 0.027 ms | 0.547 ms | — | 7.61 us | **20.38x** |
| `ewise_math/broadcast_2d` | `L` | `1024x1024` | 0.359 ms | 17.55 ms | — | 0.093 ms | **48.89x** |
| `ewise_math/conv_1d` | `S` | `N=128,K=16` | 1.28 us | 0.088 ms | — | 0.94 us | **68.54x** |
| `ewise_math/conv_1d` | `M` | `N=4096,K=64` | 0.101 ms | 0.567 ms | — | 0.022 ms | **5.59x** |
| `ewise_math/conv_1d` | `L` | `N=65536,K=128` | 2.63 ms | 12.14 ms | — | 0.103 ms | **4.63x** |
| `ewise_math/ewise_complex_arith` | `S` | `16x16` | 1.41 us | 0.110 ms | — | 2.56 us | **77.84x** |
| `ewise_math/ewise_complex_arith` | `M` | `160x160` | 0.057 ms | 5.68 ms | — | 0.018 ms | **98.84x** |
| `ewise_math/ewise_complex_arith` | `L` | `896x896` | 0.906 ms | 17.48 ms | — | 0.619 ms | **19.29x** |
| `ewise_math/ewise_real_fused` | `S` | `16x16` | 0.79 us | 1.02 ms | — | 0.08 us | **1290.08x** |
| `ewise_math/ewise_real_fused` | `M` | `160x160` | 0.234 ms | 2.20 ms | — | 9.23 us | **9.39x** |
| `ewise_math/ewise_real_fused` | `L` | `1024x1024` | 2.06 ms | 48.94 ms | — | 0.161 ms | **23.80x** |
| `ewise_math/reduce_sum_max` | `S` | `16x16` | 1.22 us | 0.082 ms | — | 0.49 us | **66.84x** |
| `ewise_math/reduce_sum_max` | `M` | `192x192` | 0.059 ms | 0.716 ms | — | 0.016 ms | **12.09x** |
| `ewise_math/reduce_sum_max` | `L` | `1024x1024` | 0.721 ms | 17.36 ms | — | 0.122 ms | **24.08x** |
| `ewise_math/transcendental_sin_exp` | `S` | `16x16` | 1.57 us | 0.184 ms | — | 3.50 us | **117.46x** |
| `ewise_math/transcendental_sin_exp` | `M` | `160x160` | 0.445 ms | 1.70 ms | — | 0.049 ms | **3.83x** |
| `ewise_math/transcendental_sin_exp` | `L` | `896x896` | 1.58 ms | 35.38 ms | — | 3.01 ms | **22.36x** |
| `indexing_mem/linear_gather_scatter` | `S` | `N=256` | 2.14 us | 0.148 ms | — | 1.42 us | **69.20x** |
| `indexing_mem/linear_gather_scatter` | `M` | `N=16384` | 0.048 ms | 1.97 ms | — | 0.057 ms | **40.67x** |
| `indexing_mem/linear_gather_scatter` | `L` | `N=524288` | 3.69 ms | 55.84 ms | — | 6.69 ms | **15.14x** |
| `indexing_mem/logical_mask_index` | `S` | `24x24` | 1.50 us | 0.155 ms | — | 1.52 us | **103.20x** |
| `indexing_mem/logical_mask_index` | `M` | `192x192` | 0.053 ms | 3.04 ms | — | 0.085 ms | **57.14x** |
| `indexing_mem/logical_mask_index` | `L` | `896x896` | 2.27 ms | 50.15 ms | — | 6.42 ms | **22.08x** |
| `indexing_mem/permute_3d` | `S` | `16x16x16` | 2.48 us | 0.080 ms | — | 1.51 us | **32.36x** |
| `indexing_mem/permute_3d` | `M` | `64x64x64` | 0.131 ms | 3.91 ms | — | 1.04 ms | **29.84x** |
| `indexing_mem/permute_3d` | `L` | `160x160x160` | 1.79 ms | 53.84 ms | — | 6.73 ms | **30.05x** |
| `indexing_mem/slice2d_axpy` | `S` | `24x24` | 2.56 us | 3.30 ms | — | 0.81 us | **1287.14x** |
| `indexing_mem/slice2d_axpy` | `M` | `160x160` | 0.083 ms | 127.44 ms | — | 0.015 ms | **1540.36x** |
| `indexing_mem/slice2d_axpy` | `L` | `640x640` | 0.248 ms | 4.36 s | — | 1.37 ms | **17568.19x** |
| `indexing_mem/transpose_2d` | `S` | `32x32` | 0.56 us | 0.390 ms | — | 0.22 us | **696.19x** |
| `indexing_mem/transpose_2d` | `M` | `256x256` | 0.069 ms | 0.964 ms | — | 0.020 ms | **13.88x** |
| `indexing_mem/transpose_2d` | `L` | `1024x1024` | 0.234 ms | 25.79 ms | — | 1.69 ms | **110.37x** |
| `linalg_dense/backslash_dense` | `S` | `16x16` | 2.76 us | 0.068 ms | — | 2.24 us | **24.80x** |
| `linalg_dense/backslash_dense` | `M` | `128x128` | 0.219 ms | 1.64 ms | — | 0.123 ms | **7.46x** |
| `linalg_dense/backslash_dense` | `L` | `512x512` | 6.95 ms | 218.21 ms | — | 4.77 ms | **31.42x** |
| `linalg_dense/chol_factor` | `S` | `16x16` | 0.86 us | 0.112 ms | — | 0.43 us | **130.34x** |
| `linalg_dense/chol_factor` | `M` | `128x128` | 0.550 ms | 1.23 ms | — | 0.051 ms | **2.24x** |
| `linalg_dense/chol_factor` | `L` | `512x512` | 8.75 ms | 47.82 ms | — | 1.33 ms | **5.46x** |
| `linalg_dense/eig_sym_values` | `S` | `16x16` | 8.27 us | 1.12 ms | — | 5.42 us | **135.39x** (!) |
| `linalg_dense/eig_sym_values` | `M` | `96x96` | 2.02 ms | 5.43 ms | — | 0.152 ms | **2.68x** (!) |
| `linalg_dense/eig_sym_values` | `L` | `256x256` | 23.62 ms | 46.64 ms | — | 2.68 ms | **1.97x** (!) |
| `linalg_dense/gemm_complex` | `S` | `16x16` | 2.30 us | 0.882 ms | — | 0.78 us | **383.38x** |
| `linalg_dense/gemm_complex` | `M` | `128x128` | 0.881 ms | 5.99 ms | — | 0.063 ms | **6.80x** |
| `linalg_dense/gemm_complex` | `L` | `384x384` | 15.28 ms | 131.87 ms | — | 2.11 ms | **8.63x** |
| `linalg_dense/gemm_real` | `S` | `16x16` | 0.69 us | 0.043 ms | — | 0.23 us | **61.96x** |
| `linalg_dense/gemm_real` | `M` | `128x128` | 0.572 ms | 3.52 ms | — | 0.023 ms | **6.15x** |
| `linalg_dense/gemm_real` | `L` | `512x512` | 8.41 ms | 146.29 ms | — | 1.61 ms | **17.40x** |
| `linalg_dense/lu_factor` | `S` | `16x16` | 2.09 us | 0.063 ms | — | 1.07 us | **30.38x** |
| `linalg_dense/lu_factor` | `M` | `128x128` | 0.464 ms | 0.925 ms | — | 0.059 ms | **1.99x** |
| `linalg_dense/lu_factor` | `L` | `384x384` | 10.65 ms | 31.73 ms | — | 1.45 ms | **2.98x** |
| `linalg_dense/qr_factor` | `S` | `16x16` | 4.12 us | 0.575 ms | — | 0.014 ms | **139.69x** |
| `linalg_dense/qr_factor` | `M` | `112x112` | 2.53 ms | 3.73 ms | — | 0.345 ms | **1.48x** |
| `linalg_dense/qr_factor` | `L` | `320x320` | 30.58 ms | 44.96 ms | — | 1.65 ms | **1.47x** |
| `linalg_dense/svd_values` | `S` | `16x16` | 0.246 ms | 0.181 ms | — | 0.030 ms | **0.73x** |
| `linalg_dense/svd_values` | `M` | `80x80` | 2.21 ms | 1.82 ms | — | 0.229 ms | **0.82x** |
| `linalg_dense/svd_values` | `L` | `224x224` | 30.10 ms | 15.58 ms | — | 1.85 ms | **0.52x** |
| `oop_containers/cell_brace_rw` | `S` | `ops=64` | 6.99 us | 9.98 ms | — | 8.67 us | **1427.11x** |
| `oop_containers/cell_brace_rw` | `M` | `ops=512` | 0.053 ms | 66.74 ms | — | 0.057 ms | **1263.24x** |
| `oop_containers/cell_brace_rw` | `L` | `ops=4096` | 0.419 ms | 504.16 ms | — | 0.450 ms | **1204.19x** |
| `oop_containers/classdef_handle_method` | `S` | `calls=100` | 0.112 ms | — | — | 3.50 us | — |
| `oop_containers/classdef_handle_method` | `M` | `calls=1000` | 1.10 ms | — | — | 0.024 ms | — |
| `oop_containers/classdef_handle_method` | `L` | `calls=8000` | 9.22 ms | — | — | 0.230 ms | — |
| `oop_containers/classdef_value_method` | `S` | `calls=100` | 0.140 ms | — | — | 3.70 us | — |
| `oop_containers/classdef_value_method` | `M` | `calls=1000` | 1.41 ms | — | — | 0.025 ms | — |
| `oop_containers/classdef_value_method` | `L` | `calls=8000` | 11.67 ms | — | — | 0.234 ms | — |
| `oop_containers/feval_indirect` | `S` | `calls=200` | 0.323 ms | — | — | 1.88 us | — |
| `oop_containers/feval_indirect` | `M` | `calls=2000` | 3.03 ms | — | — | 0.018 ms | — |
| `oop_containers/feval_indirect` | `L` | `calls=16000` | 24.00 ms | — | — | 0.147 ms | — |
| `oop_containers/struct_field_rw` | `S` | `ops=64` | 0.028 ms | 3.04 ms | — | 0.012 ms | **108.79x** |
| `oop_containers/struct_field_rw` | `M` | `ops=512` | 0.169 ms | 19.64 ms | — | 0.077 ms | **116.00x** |
| `oop_containers/struct_field_rw` | `L` | `ops=4096` | 0.964 ms | 151.28 ms | — | 0.651 ms | **156.99x** |
| `sparse_fft_ode_str/fft2_2d_real` | `S` | `16x16` | 1.84 us | 0.057 ms | — | 1.26 us | **31.12x** |
| `sparse_fft_ode_str/fft2_2d_real` | `M` | `128x128` | 0.045 ms | 0.215 ms | — | 0.073 ms | **4.81x** |
| `sparse_fft_ode_str/fft2_2d_real` | `L` | `512x512` | 0.521 ms | 11.96 ms | — | 1.82 ms | **22.96x** |
| `sparse_fft_ode_str/fft_1d_complex` | `S` | `N=256` | 1.22 us | 0.075 ms | — | 0.58 us | **61.47x** |
| `sparse_fft_ode_str/fft_1d_complex` | `M` | `N=16384` | 0.043 ms | 0.301 ms | — | 0.051 ms | **7.06x** |
| `sparse_fft_ode_str/fft_1d_complex` | `L` | `N=262144` | 0.585 ms | 10.84 ms | — | 1.41 ms | **18.51x** |
| `sparse_fft_ode_str/ode45_integrate` | `S` | `T=2` | 0.264 ms | 79.42 ms | — | 1.36 ms | **300.84x** |
| `sparse_fft_ode_str/ode45_integrate` | `M` | `T=16` | 1.56 ms | 563.50 ms | — | 0.266 ms | **362.00x** |
| `sparse_fft_ode_str/ode45_integrate` | `L` | `T=80` | 7.58 ms | 2.79 s | — | 1.26 ms | **367.92x** |
| `sparse_fft_ode_str/sparse_backslash` | `S` | `64x64` | 0.016 ms | 0.314 ms | — | 0.012 ms | **19.77x** |
| `sparse_fft_ode_str/sparse_backslash` | `M` | `576x576` | 0.650 ms | 5.99 ms | — | 0.200 ms | **9.20x** |
| `sparse_fft_ode_str/sparse_backslash` | `L` | `2704x2704` | 8.31 ms | 52.66 ms | — | 1.14 ms | **6.34x** |
| `sparse_fft_ode_str/sparse_spmv` | `S` | `64x64` | 0.51 us | 0.088 ms | — | 0.23 us | **173.02x** |
| `sparse_fft_ode_str/sparse_spmv` | `M` | `1024x1024` | 4.28 us | 0.299 ms | — | 2.40 us | **70.01x** |
| `sparse_fft_ode_str/sparse_spmv` | `L` | `6400x6400` | 0.026 ms | 1.46 ms | — | 0.015 ms | **55.15x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `S` | `items=16` | 0.010 ms | 0.163 ms | — | 0.011 ms | **15.75x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `M` | `items=128` | 0.070 ms | 0.314 ms | — | 0.049 ms | **4.47x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `L` | `items=1024` | 0.569 ms | 1.94 ms | — | 0.354 ms | **3.40x** |
| `vm_loops/anon_closure_call` | `S` | `calls=200` | 16.97 ms | — | — | 4.90 us | — |
| `vm_loops/anon_closure_call` | `M` | `calls=2000` | 180.47 ms | — | — | 0.048 ms | — |
| `vm_loops/anon_closure_call` | `L` | `calls=20000` | 1.78 s | — | — | 0.474 ms | — |
| `vm_loops/cow_inplace_mutation` | `S` | `N=256,K=64` | 3.68 us | — | — | 0.12 us | — |
| `vm_loops/cow_inplace_mutation` | `M` | `N=32768,K=512` | 0.030 ms | — | — | 5.69 us | — |
| `vm_loops/cow_inplace_mutation` | `L` | `N=524288,K=2048` | 0.263 ms | — | — | 1.19 ms | — |
| `vm_loops/horzcat_append` | `S` | `len=64` | 4.53 us | 0.990 ms | — | 0.014 ms | **218.72x** |
| `vm_loops/horzcat_append` | `M` | `len=512` | 0.027 ms | 7.42 ms | — | 0.108 ms | **274.49x** |
| `vm_loops/horzcat_append` | `L` | `len=4096` | 0.198 ms | 54.71 ms | — | 0.755 ms | **276.79x** |
| `vm_loops/local_fn_call` | `S` | `calls=200` | 8.12 ms | — | — | 1.49 us | — |
| `vm_loops/local_fn_call` | `M` | `calls=2000` | 85.89 ms | — | — | 0.015 ms | — |
| `vm_loops/local_fn_call` | `L` | `calls=20000` | 1.75 s | — | — | 0.145 ms | — |
| `vm_loops/scalar_loop` | `S` | `N=500` | 0.010 ms | 7.46 ms | — | 4.30 us | **723.09x** |
| `vm_loops/scalar_loop` | `M` | `N=10000` | 0.206 ms | 133.69 ms | — | 0.153 ms | **647.81x** |
| `vm_loops/scalar_loop` | `L` | `N=200000` | 4.62 ms | 2.63 s | — | 4.00 ms | **569.91x** |
| `vm_loops/stencil_2d` | `S` | `16x16` | 0.024 ms | — | — | 4.50 us | — |
| `vm_loops/stencil_2d` | `M` | `64x64` | 0.406 ms | — | — | 0.027 ms | — |
| `vm_loops/stencil_2d` | `L` | `192x192` | 3.77 ms | — | — | 0.257 ms | — |

## Suite: `toolboxes` (expected 27 ops)

| Engine | Ops Completed | Points Completed | Wall Time (s) |
|---|---:|---:|---:|
| `numkit` | 27 / 27 | 81 | 6.71 |
| `runmat-cpu` | 10 / 27 | 30 | 364.43 |
| `matlab` | 27 / 27 | 81 | 20.94 |
| `matlab_baseline` | 27 / 27 | 81 | 14.941 |

### Geometric Mean Speedup (`toolboxes`)

| Comparison | Tier `S` | Tier `M` | Tier `L` | Overall |
|---|---:|---:|---:|---:|
| `numkit` vs `runmat-cpu` (>1x = NumKit faster) | **19.68x** | **9.73x** | **8.63x** | **11.82x** |
| `numkit` vs `matlab` (>1x = NumKit faster) | **22.12x** | **2.48x** | **1.55x** | **4.40x** |
| `runmat-cpu` vs `matlab` (>1x = RunMat faster) | **0.50x** | **0.14x** | **0.09x** | **0.18x** |

### Category Geomean (`numkit` / `runmat-cpu`, >1x = NumKit faster)

| Category | Tier `S` | Tier `M` | Tier `L` |
|---|---:|---:|---:|
| `audio` | — | — | — |
| `cas` | — | — | — |
| `comm` | — | — | — |
| `control` | — | — | — |
| `image` | 14.53x | 13.73x | 11.47x |
| `optim` | 17.93x | 24.14x | 28.31x |
| `signal` | 22.36x | 13.58x | 7.29x |
| `stats` | 22.50x | 4.40x | 4.49x |
| `wavelet` | — | — | — |

### Per-Operation Results (Median Time)

| Operation | Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` | `numkit` vs `runmat-cpu` |
|---|---|---|---:|---:|---:|---:|---:|
| `audio/mel_spectrogram` | `S` | `N=2048` | 0.040 ms | — | — | 1.08 ms | — |
| `audio/mel_spectrogram` | `M` | `N=16384` | 0.136 ms | — | — | 1.03 ms | — |
| `audio/mel_spectrogram` | `L` | `N=131072` | 0.939 ms | — | — | 6.29 ms | — |
| `audio/mfcc_extract` | `S` | `N=2048` | 0.049 ms | — | — | 0.579 ms | — |
| `audio/mfcc_extract` | `M` | `N=16384` | 0.252 ms | — | — | 0.705 ms | — |
| `audio/mfcc_extract` | `L` | `N=131072` | 1.95 ms | — | — | 4.94 ms | — |
| `cas/sym_jacobian_eval` | `S` | `dim=3` | 0.051 ms | — | — | 8.31 ms | — |
| `cas/sym_jacobian_eval` | `M` | `dim=6` | 0.131 ms | — | — | 10.40 ms | — |
| `cas/sym_jacobian_eval` | `L` | `dim=12` | 0.394 ms | — | — | 43.45 ms | — |
| `cas/sym_poly_expand_diff` | `S` | `deg=4` | 0.038 ms | — | — | 6.28 ms | — |
| `cas/sym_poly_expand_diff` | `M` | `deg=10` | 0.161 ms | — | — | 5.31 ms | — |
| `cas/sym_poly_expand_diff` | `L` | `deg=20` | 0.648 ms | — | — | 5.23 ms | — |
| `comm/conv_viterbi_k7` | `S` | `bits=64` | 0.033 ms | — | — | 0.456 ms | — |
| `comm/conv_viterbi_k7` | `M` | `bits=1024` | 0.528 ms | — | — | 0.831 ms | — |
| `comm/conv_viterbi_k7` | `L` | `bits=8192` | 4.36 ms | — | — | 6.07 ms | — |
| `comm/ofdm_mod_demod` | `S` | `64fft,4sym` | 6.70 us | — | — | 0.257 ms | — |
| `comm/ofdm_mod_demod` | `M` | `64fft,64sym` | 0.049 ms | — | — | 0.282 ms | — |
| `comm/ofdm_mod_demod` | `L` | `64fft,512sym` | 0.388 ms | — | — | 0.725 ms | — |
| `comm/qam16_mod_demod` | `S` | `bits=256` | 8.78 us | — | — | 0.628 ms | — |
| `comm/qam16_mod_demod` | `M` | `bits=16384` | 0.391 ms | — | — | 1.08 ms | — |
| `comm/qam16_mod_demod` | `L` | `bits=262144` | 3.99 ms | — | — | 8.72 ms | — |
| `control/care_lqr_solve` | `S` | `n=4,m=2` | 0.046 ms | — | — | 0.842 ms | — |
| `control/care_lqr_solve` | `M` | `n=16,m=2` | 2.03 ms | — | — | 2.32 ms | — |
| `control/care_lqr_solve` | `L` | `n=48,m=2` | 15.58 ms | — | — | 10.27 ms | — |
| `control/freqresp_mimo` | `S` | `6st,Nw=16` | 0.036 ms | — | — | 0.685 ms | — |
| `control/freqresp_mimo` | `M` | `6st,Nw=128` | 0.269 ms | — | — | 0.774 ms | — |
| `control/freqresp_mimo` | `L` | `6st,Nw=1024` | 2.29 ms | — | — | 1.68 ms | — |
| `control/lsim_state_space` | `S` | `steps=128` | 8.52 us | — | — | 3.76 ms | — |
| `control/lsim_state_space` | `M` | `steps=2048` | 0.075 ms | — | — | 2.65 ms | — |
| `control/lsim_state_space` | `L` | `steps=32768` | 1.13 ms | — | — | 8.40 ms | — |
| `image/imdilate_disk` | `S` | `32x32` | 0.041 ms | — | — | 0.160 ms | — |
| `image/imdilate_disk` | `M` | `256x256` | 2.73 ms | — | — | 0.198 ms | — |
| `image/imdilate_disk` | `L` | `1024x1024` | 48.36 ms | — | — | 3.18 ms | — |
| `image/imfilter_2d_conv` | `S` | `32x32` | 0.023 ms | 1.48 ms | — | 0.019 ms | **64.91x** |
| `image/imfilter_2d_conv` | `M` | `256x256` | 0.308 ms | 50.00 ms | — | 0.231 ms | **162.10x** |
| `image/imfilter_2d_conv` | `L` | `1024x1024` | 3.31 ms | 762.22 ms | — | 2.03 ms | **230.04x** |
| `image/imresize_bicubic` | `S` | `32x32->1.5x` | 0.062 ms | 0.202 ms | — | 0.765 ms | **3.25x** |
| `image/imresize_bicubic` | `M` | `192x192->1.5x` | 2.23 ms | 2.59 ms | — | 0.755 ms | **1.16x** |
| `image/imresize_bicubic` | `L` | `640x640->1.5x` | 24.85 ms | 14.22 ms | — | 6.34 ms | **0.57x** |
| `image/medfilt2_3x3` | `S` | `32x32` | 0.053 ms | — | — | 0.537 ms | — |
| `image/medfilt2_3x3` | `M` | `192x192` | 2.13 ms | — | — | 0.590 ms | — |
| `image/medfilt2_3x3` | `L` | `768x768` | 33.04 ms | — | — | 5.26 ms | — |
| `optim/lsqnonlin_gauss` | `S` | `m=32,p=3` | 0.254 ms | 45.65 ms | — | 4.19 ms | **179.53x** |
| `optim/lsqnonlin_gauss` | `M` | `m=256,p=3` | 0.379 ms | 113.30 ms | — | 5.24 ms | **299.05x** |
| `optim/lsqnonlin_gauss` | `L` | `m=2048,p=3` | 1.52 ms | 580.22 ms | — | 8.24 ms | **382.73x** |
| `optim/quadprog_convex` | `S` | `n=8` | 0.352 ms | 0.630 ms | — | 0.577 ms | **1.79x** |
| `optim/quadprog_convex` | `M` | `n=32` | 1.88 ms | 3.66 ms | — | 0.504 ms | **1.95x** |
| `optim/quadprog_convex` | `L` | `n=96` | 12.47 ms | 26.11 ms | — | 0.733 ms | **2.09x** |
| `signal/filtfilt_sos` | `S` | `N=256` | 8.96 us | — | — | 0.497 ms | — |
| `signal/filtfilt_sos` | `M` | `N=8192` | 0.215 ms | — | — | 0.438 ms | — |
| `signal/filtfilt_sos` | `L` | `N=131072` | 3.46 ms | — | — | 9.84 ms | — |
| `signal/pwelch_psd` | `S` | `N=512,W=64` | 3.03 us | 0.055 ms | — | 1.24 ms | **18.19x** |
| `signal/pwelch_psd` | `M` | `N=16384,W=256` | 0.056 ms | 0.289 ms | — | 8.25 ms | **5.20x** |
| `signal/pwelch_psd` | `L` | `N=262144,W=1024` | 0.945 ms | 4.55 ms | — | 29.13 ms | **4.81x** |
| `signal/resample_polyphase` | `S` | `N=256,3/4` | 9.96 us | 0.274 ms | — | 0.913 ms | **27.50x** |
| `signal/resample_polyphase` | `M` | `N=8192,3/4` | 0.102 ms | 3.62 ms | — | 0.719 ms | **35.47x** |
| `signal/resample_polyphase` | `L` | `N=131072,3/4` | 1.61 ms | 17.75 ms | — | 2.08 ms | **11.05x** |
| `signal/xcorr_1d` | `S` | `N=256` | 3.05 us | — | — | 0.075 ms | — |
| `signal/xcorr_1d` | `M` | `N=4096` | 0.055 ms | — | — | 0.341 ms | — |
| `signal/xcorr_1d` | `L` | `N=65536` | 1.51 ms | — | — | 8.13 ms | — |
| `stats/normcdf_eval` | `S` | `N=256` | 3.38 us | 0.060 ms | — | 0.062 ms | **17.60x** |
| `stats/normcdf_eval` | `M` | `N=16384` | 0.157 ms | 0.559 ms | — | 0.122 ms | **3.55x** |
| `stats/normcdf_eval` | `L` | `N=524288` | 1.43 ms | 17.56 ms | — | 6.48 ms | **12.25x** |
| `stats/pca_svd` | `S` | `32x8` | 8.11 us | 0.422 ms | — | 0.119 ms | **52.06x** |
| `stats/pca_svd` | `M` | `256x24` | 0.204 ms | 0.767 ms | — | 0.771 ms | **3.76x** |
| `stats/pca_svd` | `L` | `2048x48` | 7.61 ms | 11.57 ms | — | 2.32 ms | **1.52x** |
| `stats/pdist_euclidean` | `S` | `32x8` | 0.019 ms | 0.163 ms | — | 7.23 us | **8.49x** |
| `stats/pdist_euclidean` | `M` | `192x16` | 1.09 ms | 8.32 ms | — | 0.034 ms | **7.63x** |
| `stats/pdist_euclidean` | `L` | `768x24` | 24.76 ms | 192.52 ms | — | 1.49 ms | **7.78x** |
| `stats/prctile_quantiles` | `S` | `32x16` | 3.16 us | 0.104 ms | — | 0.025 ms | **32.98x** |
| `stats/prctile_quantiles` | `M` | `256x64` | 0.403 ms | 1.49 ms | — | 0.104 ms | **3.69x** |
| `stats/prctile_quantiles` | `L` | `2048x128` | 8.54 ms | 23.98 ms | — | 2.46 ms | **2.81x** |
| `wavelet/modwt_1d` | `S` | `N=256,L=4` | 9.10 us | — | — | 0.674 ms | — |
| `wavelet/modwt_1d` | `M` | `N=4096,L=4` | 0.210 ms | — | — | 1.10 ms | — |
| `wavelet/modwt_1d` | `L` | `N=65536,L=4` | 2.28 ms | — | — | 25.90 ms | — |
| `wavelet/wavedec2_2d` | `S` | `32x32,L=3` | 0.035 ms | — | — | 0.732 ms | — |
| `wavelet/wavedec2_2d` | `M` | `256x256,L=3` | 1.57 ms | — | — | 2.69 ms | — |
| `wavelet/wavedec2_2d` | `L` | `1024x1024,L=3` | 35.28 ms | — | — | 82.25 ms | — |
| `wavelet/wavedec_waverec_1d` | `S` | `N=256,L=4` | 0.015 ms | — | — | 0.862 ms | — |
| `wavelet/wavedec_waverec_1d` | `M` | `N=8192,L=4` | 0.314 ms | — | — | 1.70 ms | — |
| `wavelet/wavedec_waverec_1d` | `L` | `N=131072,L=4` | 6.79 ms | — | — | 14.24 ms | — |

