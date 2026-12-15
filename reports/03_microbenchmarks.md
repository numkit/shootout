# Pillar 3: Atomic Micro-Benchmarks (`S / M / L`)

Evaluates `core_perf.m` (42 operations × 3 size tiers = 126 pts) and `toolbox_perf.m` (27 operations × 3 size tiers = 81 pts).
Ratios compare `numkit` vs `runmat-cpu` (`> 1.00x` means NumKit is faster) and each engine vs local MATLAB R2025b.

## Suite: `core` (expected 42 ops)

| Engine | Ops Completed | Points Completed | Wall Time (s) |
|---|---:|---:|---:|
| `numkit` | 42 / 42 | 126 | 6.29 |
| `runmat-cpu` | 35 / 42 | 105 | 339.19 |
| `matlab` | 42 / 42 | 126 | 10.41 |
| `matlab_baseline` | 42 / 42 | 126 | 10.08 |

### Geometric Mean Speedup (`core`)

| Comparison | Tier `S` | Tier `M` | Tier `L` | Overall |
|---|---:|---:|---:|---:|
| `numkit` vs `runmat-cpu` (>1x = NumKit faster) | **73.82x** | **29.37x** | **29.49x** | **39.98x** |
| `numkit` vs `matlab` (>1x = NumKit faster) | **0.46x** | **0.54x** | **0.58x** | **0.53x** |
| `runmat-cpu` vs `matlab` (>1x = RunMat faster) | **0.01x** | **0.02x** | **0.02x** | **0.02x** |

### Category Geomean (`numkit` / `runmat-cpu`, >1x = NumKit faster)

| Category | Tier `S` | Tier `M` | Tier `L` |
|---|---:|---:|---:|
| `data_text` | 25.07x | 10.57x | 8.23x |
| `ewise_math` | 215.74x | 21.31x | 23.32x |
| `indexing_mem` | 136.00x | 51.89x | 43.15x |
| `linalg_dense` | 59.95x | 36.85x | 35.97x |
| `oop_containers` | 195.84x | 209.89x | 201.91x |
| `sparse_fft_ode_str` | 36.36x | 20.85x | 30.62x |
| `vm_loops` | 155.07x | 168.01x | 160.50x |

### Per-Operation Results (Median Time)

| Operation | Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` | `numkit` vs `runmat-cpu` |
|---|---|---|---:|---:|---:|---:|---:|
| `data_text/accumarray_sum` | `S` | `N=256` | 4.85 us | 0.095 ms | — | 0.60 us | **19.63x** |
| `data_text/accumarray_sum` | `M` | `N=16384` | 0.019 ms | 1.58 ms | — | 0.018 ms | **81.81x** |
| `data_text/accumarray_sum` | `L` | `N=262144` | 0.189 ms | 30.25 ms | — | 0.353 ms | **159.79x** |
| `data_text/interp1_linear` | `S` | `Q=128` | 4.50 us | 0.092 ms | — | 6.11 us | **20.34x** |
| `data_text/interp1_linear` | `M` | `Q=4096` | 0.013 ms | 0.194 ms | — | 0.030 ms | **14.61x** |
| `data_text/interp1_linear` | `L` | `Q=65536` | 0.084 ms | 1.85 ms | — | 0.089 ms | **22.07x** |
| `data_text/ismember_1d` | `S` | `N=128` | 5.95 us | 0.065 ms | — | 2.23 us | **10.94x** |
| `data_text/ismember_1d` | `M` | `N=8192` | 0.110 ms | 0.390 ms | — | 0.060 ms | **3.54x** |
| `data_text/ismember_1d` | `L` | `N=131072` | 3.09 ms | 7.31 ms | — | 0.878 ms | **2.37x** |
| `data_text/sort_1d` | `S` | `N=128` | 1.86 us | 0.081 ms | — | 0.59 us | **43.34x** |
| `data_text/sort_1d` | `M` | `N=8192` | 0.071 ms | 0.561 ms | — | 0.128 ms | **7.88x** |
| `data_text/sort_1d` | `L` | `N=131072` | 4.76 ms | 8.96 ms | — | 1.87 ms | **1.88x** |
| `data_text/sortrows_2d` | `S` | `128x2` | 9.85 us | 0.145 ms | — | 2.39 us | **14.76x** |
| `data_text/sortrows_2d` | `M` | `8192x2` | 0.248 ms | 2.41 ms | — | 0.304 ms | **9.72x** |
| `data_text/sortrows_2d` | `L` | `131072x2` | 2.88 ms | 34.68 ms | — | 4.85 ms | **12.04x** |
| `data_text/unique_1d` | `S` | `N=128` | 0.77 us | 0.069 ms | — | 2.11 us | **88.92x** |
| `data_text/unique_1d` | `M` | `N=8192` | 0.268 ms | 1.15 ms | — | 0.090 ms | **4.29x** |
| `data_text/unique_1d` | `L` | `N=131072` | 6.35 ms | 10.44 ms | — | 2.02 ms | **1.65x** |
| `ewise_math/broadcast_2d` | `S` | `16x16` | 3.20 us | 0.069 ms | — | 0.28 us | **21.55x** |
| `ewise_math/broadcast_2d` | `M` | `192x192` | 0.026 ms | 0.547 ms | — | 7.61 us | **21.28x** |
| `ewise_math/broadcast_2d` | `L` | `1024x1024` | 0.346 ms | 17.55 ms | — | 0.093 ms | **50.79x** |
| `ewise_math/conv_1d` | `S` | `N=128,K=16` | 4.50 us | 0.088 ms | — | 0.94 us | **19.48x** |
| `ewise_math/conv_1d` | `M` | `N=4096,K=64` | 0.091 ms | 0.567 ms | — | 0.022 ms | **6.23x** |
| `ewise_math/conv_1d` | `L` | `N=65536,K=128` | 2.53 ms | 12.14 ms | — | 0.103 ms | **4.80x** |
| `ewise_math/ewise_complex_arith` | `S` | `16x16` | 0.18 us | 0.110 ms | — | 2.56 us | **605.97x** |
| `ewise_math/ewise_complex_arith` | `M` | `160x160` | 0.090 ms | 5.68 ms | — | 0.018 ms | **63.37x** |
| `ewise_math/ewise_complex_arith` | `L` | `896x896` | 2.34 ms | 17.48 ms | — | 0.619 ms | **7.46x** |
| `ewise_math/ewise_real_fused` | `S` | `16x16` | 0.05 us | 1.02 ms | — | 0.08 us | **22734.07x** |
| `ewise_math/ewise_real_fused` | `M` | `160x160` | 0.110 ms | 2.20 ms | — | 9.23 us | **19.94x** |
| `ewise_math/ewise_real_fused` | `L` | `1024x1024` | 0.981 ms | 48.94 ms | — | 0.161 ms | **49.89x** |
| `ewise_math/reduce_sum_max` | `S` | `16x16` | 0.19 us | 0.082 ms | — | 0.49 us | **421.72x** |
| `ewise_math/reduce_sum_max` | `M` | `192x192` | 0.027 ms | 0.716 ms | — | 0.016 ms | **26.19x** |
| `ewise_math/reduce_sum_max` | `L` | `1024x1024` | 0.425 ms | 17.36 ms | — | 0.122 ms | **40.82x** |
| `ewise_math/transcendental_sin_exp` | `S` | `16x16` | 4.45 us | 0.184 ms | — | 3.50 us | **41.34x** |
| `ewise_math/transcendental_sin_exp` | `M` | `160x160` | 0.080 ms | 1.70 ms | — | 0.049 ms | **21.37x** |
| `ewise_math/transcendental_sin_exp` | `L` | `896x896` | 0.815 ms | 35.38 ms | — | 3.01 ms | **43.40x** |
| `indexing_mem/linear_gather_scatter` | `S` | `N=256` | 7.45 us | 0.148 ms | — | 1.42 us | **19.91x** |
| `indexing_mem/linear_gather_scatter` | `M` | `N=16384` | 0.047 ms | 1.97 ms | — | 0.057 ms | **41.69x** |
| `indexing_mem/linear_gather_scatter` | `L` | `N=524288` | 3.90 ms | 55.84 ms | — | 6.69 ms | **14.33x** |
| `indexing_mem/logical_mask_index` | `S` | `24x24` | 0.84 us | 0.155 ms | — | 1.52 us | **183.72x** |
| `indexing_mem/logical_mask_index` | `M` | `192x192` | 0.166 ms | 3.04 ms | — | 0.085 ms | **18.33x** |
| `indexing_mem/logical_mask_index` | `L` | `896x896` | 6.05 ms | 50.15 ms | — | 6.42 ms | **8.29x** |
| `indexing_mem/permute_3d` | `S` | `16x16x16` | 1.46 us | 0.080 ms | — | 1.51 us | **55.03x** |
| `indexing_mem/permute_3d` | `M` | `64x64x64` | 0.335 ms | 3.91 ms | — | 1.04 ms | **11.68x** |
| `indexing_mem/permute_3d` | `L` | `160x160x160` | 9.50 ms | 53.84 ms | — | 6.73 ms | **5.67x** |
| `indexing_mem/slice2d_axpy` | `S` | `24x24` | 0.019 ms | 3.30 ms | — | 0.81 us | **175.41x** |
| `indexing_mem/slice2d_axpy` | `M` | `160x160` | 0.064 ms | 127.44 ms | — | 0.015 ms | **1987.02x** |
| `indexing_mem/slice2d_axpy` | `L` | `640x640` | 0.350 ms | 4.36 s | — | 1.37 ms | **12447.86x** |
| `indexing_mem/transpose_2d` | `S` | `32x32` | 0.30 us | 0.390 ms | — | 0.22 us | **1317.12x** |
| `indexing_mem/transpose_2d` | `M` | `256x256` | 0.045 ms | 0.964 ms | — | 0.020 ms | **21.22x** |
| `indexing_mem/transpose_2d` | `L` | `1024x1024` | 1.44 ms | 25.79 ms | — | 1.69 ms | **17.85x** |
| `linalg_dense/backslash_dense` | `S` | `16x16` | 3.70 us | 0.068 ms | — | 2.24 us | **18.48x** |
| `linalg_dense/backslash_dense` | `M` | `128x128` | 0.045 ms | 1.64 ms | — | 0.123 ms | **36.47x** |
| `linalg_dense/backslash_dense` | `L` | `512x512` | 3.15 ms | 218.21 ms | — | 4.77 ms | **69.38x** |
| `linalg_dense/chol_factor` | `S` | `16x16` | 3.55 us | 0.112 ms | — | 0.43 us | **31.47x** |
| `linalg_dense/chol_factor` | `M` | `128x128` | 0.038 ms | 1.23 ms | — | 0.051 ms | **32.55x** |
| `linalg_dense/chol_factor` | `L` | `512x512` | 0.884 ms | 47.82 ms | — | 1.33 ms | **54.11x** |
| `linalg_dense/eig_sym_values` | `S` | `16x16` | 0.010 ms | 1.12 ms | — | 5.42 us | **109.26x** (!) |
| `linalg_dense/eig_sym_values` | `M` | `96x96` | 0.204 ms | 5.43 ms | — | 0.152 ms | **26.63x** (!) |
| `linalg_dense/eig_sym_values` | `L` | `256x256` | 2.37 ms | 46.64 ms | — | 2.68 ms | **19.66x** (!) |
| `linalg_dense/gemm_complex` | `S` | `16x16` | 1.13 us | 0.882 ms | — | 0.78 us | **781.71x** |
| `linalg_dense/gemm_complex` | `M` | `128x128` | 0.080 ms | 5.99 ms | — | 0.063 ms | **75.23x** |
| `linalg_dense/gemm_complex` | `L` | `384x384` | 2.33 ms | 131.87 ms | — | 2.11 ms | **56.54x** |
| `linalg_dense/gemm_real` | `S` | `16x16` | 0.14 us | 0.043 ms | — | 0.23 us | **296.47x** |
| `linalg_dense/gemm_real` | `M` | `128x128` | 0.026 ms | 3.52 ms | — | 0.023 ms | **134.64x** |
| `linalg_dense/gemm_real` | `L` | `512x512` | 1.28 ms | 146.29 ms | — | 1.61 ms | **113.95x** |
| `linalg_dense/lu_factor` | `S` | `16x16` | 4.95 us | 0.063 ms | — | 1.07 us | **12.81x** |
| `linalg_dense/lu_factor` | `M` | `128x128` | 0.050 ms | 0.925 ms | — | 0.059 ms | **18.65x** |
| `linalg_dense/lu_factor` | `L` | `384x384` | 1.31 ms | 31.73 ms | — | 1.45 ms | **24.31x** |
| `linalg_dense/qr_factor` | `S` | `16x16` | 7.05 us | 0.575 ms | — | 0.014 ms | **81.61x** |
| `linalg_dense/qr_factor` | `M` | `112x112` | 0.181 ms | 3.73 ms | — | 0.345 ms | **20.59x** |
| `linalg_dense/qr_factor` | `L` | `320x320` | 3.85 ms | 44.96 ms | — | 1.65 ms | **11.69x** |
| `linalg_dense/svd_values` | `S` | `16x16` | 9.15 us | 0.181 ms | — | 0.030 ms | **19.75x** |
| `linalg_dense/svd_values` | `M` | `80x80` | 0.091 ms | 1.82 ms | — | 0.229 ms | **19.96x** |
| `linalg_dense/svd_values` | `L` | `224x224` | 1.37 ms | 15.58 ms | — | 1.85 ms | **11.34x** |
| `oop_containers/cell_brace_rw` | `S` | `ops=64` | 0.019 ms | 9.98 ms | — | 8.67 us | **533.76x** |
| `oop_containers/cell_brace_rw` | `M` | `ops=512` | 0.147 ms | 66.74 ms | — | 0.057 ms | **454.34x** |
| `oop_containers/cell_brace_rw` | `L` | `ops=4096` | 1.19 ms | 504.16 ms | — | 0.450 ms | **424.61x** |
| `oop_containers/classdef_handle_method` | `S` | `calls=100` | 0.325 ms | — | — | 3.50 us | — |
| `oop_containers/classdef_handle_method` | `M` | `calls=1000` | 1.94 ms | — | — | 0.024 ms | — |
| `oop_containers/classdef_handle_method` | `L` | `calls=8000` | 11.37 ms | — | — | 0.230 ms | — |
| `oop_containers/classdef_value_method` | `S` | `calls=100` | 0.263 ms | — | — | 3.70 us | — |
| `oop_containers/classdef_value_method` | `M` | `calls=1000` | 2.69 ms | — | — | 0.025 ms | — |
| `oop_containers/classdef_value_method` | `L` | `calls=8000` | 16.28 ms | — | — | 0.234 ms | — |
| `oop_containers/feval_indirect` | `S` | `calls=200` | 0.075 ms | — | — | 1.88 us | — |
| `oop_containers/feval_indirect` | `M` | `calls=2000` | 0.584 ms | — | — | 0.018 ms | — |
| `oop_containers/feval_indirect` | `L` | `calls=16000` | 4.96 ms | — | — | 0.147 ms | — |
| `oop_containers/struct_field_rw` | `S` | `ops=64` | 0.042 ms | 3.04 ms | — | 0.012 ms | **71.85x** |
| `oop_containers/struct_field_rw` | `M` | `ops=512` | 0.203 ms | 19.64 ms | — | 0.077 ms | **96.97x** |
| `oop_containers/struct_field_rw` | `L` | `ops=4096` | 1.58 ms | 151.28 ms | — | 0.651 ms | **96.02x** |
| `sparse_fft_ode_str/fft2_2d_real` | `S` | `16x16` | 5.15 us | 0.057 ms | — | 1.26 us | **11.14x** |
| `sparse_fft_ode_str/fft2_2d_real` | `M` | `128x128` | 0.041 ms | 0.215 ms | — | 0.073 ms | **5.27x** |
| `sparse_fft_ode_str/fft2_2d_real` | `L` | `512x512` | 0.262 ms | 11.96 ms | — | 1.82 ms | **45.62x** |
| `sparse_fft_ode_str/fft_1d_complex` | `S` | `N=256` | 5.25 us | 0.075 ms | — | 0.58 us | **14.29x** |
| `sparse_fft_ode_str/fft_1d_complex` | `M` | `N=16384` | 0.042 ms | 0.301 ms | — | 0.051 ms | **7.22x** |
| `sparse_fft_ode_str/fft_1d_complex` | `L` | `N=262144` | 1.64 ms | 10.84 ms | — | 1.41 ms | **6.59x** |
| `sparse_fft_ode_str/ode45_integrate` | `S` | `T=2` | 0.250 ms | 79.42 ms | — | 1.36 ms | **317.08x** |
| `sparse_fft_ode_str/ode45_integrate` | `M` | `T=16` | 1.63 ms | 563.50 ms | — | 0.266 ms | **345.31x** |
| `sparse_fft_ode_str/ode45_integrate` | `L` | `T=80` | 7.89 ms | 2.79 s | — | 1.26 ms | **353.70x** |
| `sparse_fft_ode_str/sparse_backslash` | `S` | `64x64` | 0.014 ms | 0.314 ms | — | 0.012 ms | **22.83x** |
| `sparse_fft_ode_str/sparse_backslash` | `M` | `576x576` | 0.318 ms | 5.99 ms | — | 0.200 ms | **18.80x** |
| `sparse_fft_ode_str/sparse_backslash` | `L` | `2704x2704` | 1.47 ms | 52.66 ms | — | 1.14 ms | **35.71x** |
| `sparse_fft_ode_str/sparse_spmv` | `S` | `64x64` | 0.53 us | 0.088 ms | — | 0.23 us | **167.45x** |
| `sparse_fft_ode_str/sparse_spmv` | `M` | `1024x1024` | 4.07 us | 0.299 ms | — | 2.40 us | **73.45x** |
| `sparse_fft_ode_str/sparse_spmv` | `L` | `6400x6400` | 0.024 ms | 1.46 ms | — | 0.015 ms | **60.90x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `S` | `items=16` | 0.014 ms | 0.163 ms | — | 0.011 ms | **11.98x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `M` | `items=128` | 0.069 ms | 0.314 ms | — | 0.049 ms | **4.52x** |
| `sparse_fft_ode_str/sprintf_and_regexp` | `L` | `items=1024` | 0.544 ms | 1.94 ms | — | 0.354 ms | **3.56x** |
| `vm_loops/anon_closure_call` | `S` | `calls=200` | 0.155 ms | — | — | 4.90 us | — |
| `vm_loops/anon_closure_call` | `M` | `calls=2000` | 1.49 ms | — | — | 0.048 ms | — |
| `vm_loops/anon_closure_call` | `L` | `calls=20000` | 13.66 ms | — | — | 0.474 ms | — |
| `vm_loops/cow_inplace_mutation` | `S` | `N=256,K=64` | 0.47 us | — | — | 0.12 us | — |
| `vm_loops/cow_inplace_mutation` | `M` | `N=32768,K=512` | 0.010 ms | — | — | 5.69 us | — |
| `vm_loops/cow_inplace_mutation` | `L` | `N=524288,K=2048` | 0.573 ms | — | — | 1.19 ms | — |
| `vm_loops/horzcat_append` | `S` | `len=64` | 0.09 us | 0.990 ms | — | 0.014 ms | **11515.62x** (!) |
| `vm_loops/horzcat_append` | `M` | `len=512` | 0.56 us | 7.42 ms | — | 0.108 ms | **13225.49x** (!) |
| `vm_loops/horzcat_append` | `L` | `len=4096` | 4.15 us | 54.71 ms | — | 0.755 ms | **13174.12x** (!) |
| `vm_loops/local_fn_call` | `S` | `calls=200` | 0.34 us | — | — | 1.49 us | — |
| `vm_loops/local_fn_call` | `M` | `calls=2000` | 3.68 us | — | — | 0.015 ms | — |
| `vm_loops/local_fn_call` | `L` | `calls=20000` | 0.038 ms | — | — | 0.145 ms | — |
| `vm_loops/scalar_loop` | `S` | `N=500` | 0.048 ms | 7.46 ms | — | 4.30 us | **155.07x** |
| `vm_loops/scalar_loop` | `M` | `N=10000` | 0.796 ms | 133.69 ms | — | 0.153 ms | **168.01x** |
| `vm_loops/scalar_loop` | `L` | `N=200000` | 16.41 ms | 2.63 s | — | 4.00 ms | **160.50x** |
| `vm_loops/stencil_2d` | `S` | `16x16` | 0.059 ms | — | — | 4.50 us | — |
| `vm_loops/stencil_2d` | `M` | `64x64` | 0.581 ms | — | — | 0.027 ms | — |
| `vm_loops/stencil_2d` | `L` | `192x192` | 5.33 ms | — | — | 0.257 ms | — |

## Suite: `toolboxes` (expected 27 ops)

| Engine | Ops Completed | Points Completed | Wall Time (s) |
|---|---:|---:|---:|
| `numkit` | 27 / 27 | 81 | 7.23 |
| `runmat-cpu` | 10 / 27 | 30 | 364.43 |
| `matlab` | 27 / 27 | 81 | 20.94 |
| `matlab_baseline` | 27 / 27 | 81 | 14.941 |

### Geometric Mean Speedup (`toolboxes`)

| Comparison | Tier `S` | Tier `M` | Tier `L` | Overall |
|---|---:|---:|---:|---:|
| `numkit` vs `runmat-cpu` (>1x = NumKit faster) | **12.98x** | **7.07x** | **6.38x** | **8.36x** |
| `numkit` vs `matlab` (>1x = NumKit faster) | **17.76x** | **2.15x** | **1.45x** | **3.81x** |
| `runmat-cpu` vs `matlab` (>1x = RunMat faster) | **0.50x** | **0.14x** | **0.09x** | **0.18x** |

### Category Geomean (`numkit` / `runmat-cpu`, >1x = NumKit faster)

| Category | Tier `S` | Tier `M` | Tier `L` |
|---|---:|---:|---:|
| `audio` | — | — | — |
| `cas` | — | — | — |
| `comm` | — | — | — |
| `control` | — | — | — |
| `image` | 10.31x | 10.45x | 6.39x |
| `optim` | 12.11x | 21.09x | 33.69x |
| `signal` | 12.59x | 8.04x | 4.24x |
| `stats` | 15.31x | 3.15x | 3.40x |
| `wavelet` | — | — | — |

### Per-Operation Results (Median Time)

| Operation | Tier | Shape | `numkit` | `runmat-cpu` | `runmat-gpu` | `matlab` | `numkit` vs `runmat-cpu` |
|---|---|---|---:|---:|---:|---:|---:|
| `audio/mel_spectrogram` | `S` | `N=2048` | 0.069 ms | — | — | 1.08 ms | — |
| `audio/mel_spectrogram` | `M` | `N=16384` | 0.247 ms | — | — | 1.03 ms | — |
| `audio/mel_spectrogram` | `L` | `N=131072` | 1.63 ms | — | — | 6.29 ms | — |
| `audio/mfcc_extract` | `S` | `N=2048` | 0.080 ms | — | — | 0.579 ms | — |
| `audio/mfcc_extract` | `M` | `N=16384` | 0.412 ms | — | — | 0.705 ms | — |
| `audio/mfcc_extract` | `L` | `N=131072` | 3.43 ms | — | — | 4.94 ms | — |
| `cas/sym_jacobian_eval` | `S` | `dim=3` | 0.046 ms | — | — | 8.31 ms | — |
| `cas/sym_jacobian_eval` | `M` | `dim=6` | 0.123 ms | — | — | 10.40 ms | — |
| `cas/sym_jacobian_eval` | `L` | `dim=12` | 0.416 ms | — | — | 43.45 ms | — |
| `cas/sym_poly_expand_diff` | `S` | `deg=4` | 0.047 ms | — | — | 6.28 ms | — |
| `cas/sym_poly_expand_diff` | `M` | `deg=10` | 0.156 ms | — | — | 5.31 ms | — |
| `cas/sym_poly_expand_diff` | `L` | `deg=20` | 0.611 ms | — | — | 5.23 ms | — |
| `comm/conv_viterbi_k7` | `S` | `bits=64` | 0.048 ms | — | — | 0.456 ms | — |
| `comm/conv_viterbi_k7` | `M` | `bits=1024` | 0.811 ms | — | — | 0.831 ms | — |
| `comm/conv_viterbi_k7` | `L` | `bits=8192` | 6.24 ms | — | — | 6.07 ms | — |
| `comm/ofdm_mod_demod` | `S` | `64fft,4sym` | 9.04 us | — | — | 0.257 ms | — |
| `comm/ofdm_mod_demod` | `M` | `64fft,64sym` | 0.055 ms | — | — | 0.282 ms | — |
| `comm/ofdm_mod_demod` | `L` | `64fft,512sym` | 0.579 ms | — | — | 0.725 ms | — |
| `comm/qam16_mod_demod` | `S` | `bits=256` | 0.015 ms | — | — | 0.628 ms | — |
| `comm/qam16_mod_demod` | `M` | `bits=16384` | 0.674 ms | — | — | 1.08 ms | — |
| `comm/qam16_mod_demod` | `L` | `bits=262144` | 6.24 ms | — | — | 8.72 ms | — |
| `control/care_lqr_solve` | `S` | `n=4,m=2` | 0.024 ms | — | — | 0.842 ms | — |
| `control/care_lqr_solve` | `M` | `n=16,m=2` | 2.46 ms | — | — | 2.32 ms | — |
| `control/care_lqr_solve` | `L` | `n=48,m=2` | 3.16 ms | — | — | 10.27 ms | — |
| `control/freqresp_mimo` | `S` | `6st,Nw=16` | 0.061 ms | — | — | 0.685 ms | — |
| `control/freqresp_mimo` | `M` | `6st,Nw=128` | 0.347 ms | — | — | 0.774 ms | — |
| `control/freqresp_mimo` | `L` | `6st,Nw=1024` | 3.23 ms | — | — | 1.68 ms | — |
| `control/lsim_state_space` | `S` | `steps=128` | 7.97 us | — | — | 3.76 ms | — |
| `control/lsim_state_space` | `M` | `steps=2048` | 0.097 ms | — | — | 2.65 ms | — |
| `control/lsim_state_space` | `L` | `steps=32768` | 1.85 ms | — | — | 8.40 ms | — |
| `image/imdilate_disk` | `S` | `32x32` | 0.018 ms | — | — | 0.160 ms | — |
| `image/imdilate_disk` | `M` | `256x256` | 0.415 ms | — | — | 0.198 ms | — |
| `image/imdilate_disk` | `L` | `1024x1024` | 4.32 ms | — | — | 3.18 ms | — |
| `image/imfilter_2d_conv` | `S` | `32x32` | 0.040 ms | 1.48 ms | — | 0.019 ms | **36.70x** |
| `image/imfilter_2d_conv` | `M` | `256x256` | 0.563 ms | 50.00 ms | — | 0.231 ms | **88.81x** |
| `image/imfilter_2d_conv` | `L` | `1024x1024` | 5.95 ms | 762.22 ms | — | 2.03 ms | **128.01x** |
| `image/imresize_bicubic` | `S` | `32x32->1.5x` | 0.070 ms | 0.202 ms | — | 0.765 ms | **2.90x** |
| `image/imresize_bicubic` | `M` | `192x192->1.5x` | 2.11 ms | 2.59 ms | — | 0.755 ms | **1.23x** |
| `image/imresize_bicubic` | `L` | `640x640->1.5x` | 44.58 ms | 14.22 ms | — | 6.34 ms | **0.32x** |
| `image/medfilt2_3x3` | `S` | `32x32` | 0.018 ms | — | — | 0.537 ms | — |
| `image/medfilt2_3x3` | `M` | `192x192` | 0.547 ms | — | — | 0.590 ms | — |
| `image/medfilt2_3x3` | `L` | `768x768` | 2.43 ms | — | — | 5.26 ms | — |
| `optim/lsqnonlin_gauss` | `S` | `m=32,p=3` | 0.399 ms | 45.65 ms | — | 4.19 ms | **114.39x** |
| `optim/lsqnonlin_gauss` | `M` | `m=256,p=3` | 0.503 ms | 113.30 ms | — | 5.24 ms | **225.38x** |
| `optim/lsqnonlin_gauss` | `L` | `m=2048,p=3` | 1.10 ms | 580.22 ms | — | 8.24 ms | **528.24x** |
| `optim/quadprog_convex` | `S` | `n=8` | 0.491 ms | 0.630 ms | — | 0.577 ms | **1.28x** |
| `optim/quadprog_convex` | `M` | `n=32` | 1.85 ms | 3.66 ms | — | 0.504 ms | **1.97x** |
| `optim/quadprog_convex` | `L` | `n=96` | 12.15 ms | 26.11 ms | — | 0.733 ms | **2.15x** |
| `signal/filtfilt_sos` | `S` | `N=256` | 0.013 ms | — | — | 0.497 ms | — |
| `signal/filtfilt_sos` | `M` | `N=8192` | 0.378 ms | — | — | 0.438 ms | — |
| `signal/filtfilt_sos` | `L` | `N=131072` | 6.64 ms | — | — | 9.84 ms | — |
| `signal/pwelch_psd` | `S` | `N=512,W=64` | 5.31 us | 0.055 ms | — | 1.24 ms | **10.36x** |
| `signal/pwelch_psd` | `M` | `N=16384,W=256` | 0.088 ms | 0.289 ms | — | 8.25 ms | **3.29x** |
| `signal/pwelch_psd` | `L` | `N=262144,W=1024` | 1.60 ms | 4.55 ms | — | 29.13 ms | **2.84x** |
| `signal/resample_polyphase` | `S` | `N=256,3/4` | 0.018 ms | 0.274 ms | — | 0.913 ms | **15.32x** |
| `signal/resample_polyphase` | `M` | `N=8192,3/4` | 0.185 ms | 3.62 ms | — | 0.719 ms | **19.63x** |
| `signal/resample_polyphase` | `L` | `N=131072,3/4` | 2.81 ms | 17.75 ms | — | 2.08 ms | **6.32x** |
| `signal/xcorr_1d` | `S` | `N=256` | 5.60 us | — | — | 0.075 ms | — |
| `signal/xcorr_1d` | `M` | `N=4096` | 0.098 ms | — | — | 0.341 ms | — |
| `signal/xcorr_1d` | `L` | `N=65536` | 3.06 ms | — | — | 8.13 ms | — |
| `stats/normcdf_eval` | `S` | `N=256` | 6.40 us | 0.060 ms | — | 0.062 ms | **9.31x** |
| `stats/normcdf_eval` | `M` | `N=16384` | 0.212 ms | 0.559 ms | — | 0.122 ms | **2.64x** |
| `stats/normcdf_eval` | `L` | `N=524288` | 1.48 ms | 17.56 ms | — | 6.48 ms | **11.84x** |
| `stats/pca_svd` | `S` | `32x8` | 6.91 us | 0.422 ms | — | 0.119 ms | **61.04x** |
| `stats/pca_svd` | `M` | `256x24` | 0.222 ms | 0.767 ms | — | 0.771 ms | **3.46x** |
| `stats/pca_svd` | `L` | `2048x48` | 12.59 ms | 11.57 ms | — | 2.32 ms | **0.92x** |
| `stats/pdist_euclidean` | `S` | `32x8` | 0.036 ms | 0.163 ms | — | 7.23 us | **4.56x** |
| `stats/pdist_euclidean` | `M` | `192x16` | 1.87 ms | 8.32 ms | — | 0.034 ms | **4.45x** |
| `stats/pdist_euclidean` | `L` | `768x24` | 45.28 ms | 192.52 ms | — | 1.49 ms | **4.25x** |
| `stats/prctile_quantiles` | `S` | `32x16` | 4.93 us | 0.104 ms | — | 0.025 ms | **21.18x** |
| `stats/prctile_quantiles` | `M` | `256x64` | 0.610 ms | 1.49 ms | — | 0.104 ms | **2.43x** |
| `stats/prctile_quantiles` | `L` | `2048x128` | 8.26 ms | 23.98 ms | — | 2.46 ms | **2.90x** |
| `wavelet/modwt_1d` | `S` | `N=256,L=4` | 0.015 ms | — | — | 0.674 ms | — |
| `wavelet/modwt_1d` | `M` | `N=4096,L=4` | 0.231 ms | — | — | 1.10 ms | — |
| `wavelet/modwt_1d` | `L` | `N=65536,L=4` | 4.29 ms | — | — | 25.90 ms | — |
| `wavelet/wavedec2_2d` | `S` | `32x32,L=3` | 0.033 ms | — | — | 0.732 ms | — |
| `wavelet/wavedec2_2d` | `M` | `256x256,L=3` | 1.48 ms | — | — | 2.69 ms | — |
| `wavelet/wavedec2_2d` | `L` | `1024x1024,L=3` | 51.72 ms | — | — | 82.25 ms | — |
| `wavelet/wavedec_waverec_1d` | `S` | `N=256,L=4` | 0.016 ms | — | — | 0.862 ms | — |
| `wavelet/wavedec_waverec_1d` | `M` | `N=8192,L=4` | 0.312 ms | — | — | 1.70 ms | — |
| `wavelet/wavedec_waverec_1d` | `L` | `N=131072,L=4` | 5.97 ms | — | — | 14.24 ms | — |

