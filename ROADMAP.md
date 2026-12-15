# NumKit Parity & Leadership Roadmap (`numkit/shootout`)

Baseline measured on **Windows 11 x64, Intel Core Ultra 9 275HX (24 cores / 24 threads), 63.4 GiB RAM, NVIDIA RTX 5080 Laptop GPU** against **MATLAB R2025b** and **RunMat v0.7.4**.

---

## P0 — Correctness & AOT Completeness (`168/168` Conformance & `8/8` Kernels)

- [x] **P0.1 Cyclic `handle` teardown (`0xC0000374`)** — `bundle/modules/numkit/src/engine/handle_lifecycle.cpp`
  - **Root cause:** In `Engine::teardownAllHandleStates_()`, cyclic `ObjectState` graphs without a `delete` method (`liveHandleHead`) had `st->props.clear()` invoked while iterating raw `ObjectState *st`. Destroying `"Next"` dropped the partner's refcount to `0`, synchronously freeing `st` via partner `"Prev"` while `st->props.clear()` was still running and before `st->native.reset()`.
  - **Fix:** Move `props` and `native` out of all `liveHandleHead` nodes into local arrays after `unlinkFromRegistry()` + `deleted = true`, then clear the detached containers once no raw `ObjectState *` is dereferenced.
  - **Baseline -> Target -> Achieved:** `167/168 (99.4%)` -> `168/168 (100.0%)` -> **`168/168 (100.0%)`** (`0` mismatches, `0` errors).

- [x] **P0.2 `numkit build` AOT indexing, AVX2 flags & ergonomics** — `bundle/modules/codegen/src/{inference.cpp,type_lattice.cpp,aot.cpp,emitter_expr.cpp,emitter_program.cpp}`
  - **Root cause:**
    1. `inference.cpp` / `type_lattice.cpp`: `zeros(1, n)` / `zeros(n, 1)` (`KnownDims(1, N)` / `KnownDims(N, 1)`) failed `cs.isVector1D()` on `1-D` indexed writes `px(i) = ...` and collapsed to `Shape::unknown()`, rejecting `k05_nbody_symplectic.m`, `k08_householder_qr_m.m`, and `_x20` loop wrappers.
    2. `aot.cpp`: MSVC `cl.exe` ran only `/O2` (missing `/arch:AVX2 /fp:contract /Gw`), and `zig c++` / Clang standalone `.exe` lacked `-mcpu=native` / `-march=native`.
    3. Ergonomics: `t0 = tic;` without parens and top-level scripts calling concrete local functions.
  - **Baseline -> Target -> Achieved:** `6/8` AOT kernels -> `8/8` AOT kernels -> **`8/8` AOT kernels** (`0.368–7.78 ms` pure compute, `10–21 KB` binaries, **`8155.3x`** geomean speedup vs `runmat-cpu`; VM+JIT `0.177–7.91 ms`, **`6921.6x`** vs `runmat-cpu`).

---

## P1 — Dense Linear Algebra & Elementwise/Pipeline Compute Parity vs MATLAB MKL

- [x] **P1.1 Dense BLAS-3 (`GEMM`) & native `single` linear algebra** — `keelcpp/linalg`, `bundle/modules/linalg`
  - Enabled `/arch:AVX2 /fp:contract` on x64 MSVC for `keel_linalg`, `keel_fft`, `keel_sparse` (and `/arch:AVX2` without `/fp:contract` on `keel_vmath` and `numkit_math` to preserve exact IEEE two-step MAC parity).
  - Specialized `MicrokernelReal<2, 6>` in `blas3_microkernels_inl.h` for zero-spill 16-YMM register allocation.
  - Replaced static 2D slicing + dual barriers in `GemmRealMtWorker` / `GemmComplexMtWorker` (`blas3_highway.cpp`) with atomic dynamic macro-tile stealing for hybrid P+E CPUs.
  - Eliminated unnecessary `widenSingleToDouble` in `numkit/linalg` where `keel::linalg` natively supports `f32`/`c32`.
  - **Baseline -> Target -> Achieved (`1024×1024`):**
    - `gemm_f32/N1024`: `53.7 ms` -> `< 10 ms` -> **`2.80 ms`** (MATLAB `3.45 ms`, RunMat `4.08 s`).
    - `gemm_f64/N1024`: `78.3 ms` -> `< 20 ms` -> **`5.68 ms`** (MATLAB `11.50 ms`, RunMat `3.53 s`).
    - `gemm_f64/N2048`: **`32.94 ms`** (MATLAB `48.97 ms`, RunMat timed out).

- [x] **P1.2 Dense LAPACK (`svd`, `chol`, `lu`, `qr`, `mldivide` `\`)** — `keelcpp/linalg`, `bundle/modules/linalg`
  - `svd`: Called `SvdJob::None` in `svd_values` and `SvdJob::Reduced` for `'econ'`; implemented blocked bidiagonalization + secular solve in `svd.cpp`.
  - `chol`: Tuned `kMinBlockedMt` and `nb` in `cholesky_ldl.cpp`.
  - `lu` & `\`: Added `lu(A, 'vector')` O(m) vector perm fast path without allocating `m×m` `P`; added structural fast paths in dense `la_solve`; parallelized `laswp`.
  - `qr`: Avoided `Q` materialization when output 0 is ignored (`[~, R] = qr(A)`) in `qr_lq.cpp`.
  - **Baseline -> Target -> Achieved:**
    - `linalg_svd/N512`: `103.2 ms` -> `< 25 ms` -> **`12.60 ms`** (RunMat `67.47 ms`, MATLAB `13.20 ms`).
    - `linalg_chol/N1024`: `22.0 ms` -> `< 5 ms` -> **`5.98 ms`** (RunMat `712.20 ms`, MATLAB `2.32 ms`).
    - `linalg_lu/N1024`: **`14.40 ms`** (RunMat `519.61 ms`, MATLAB `25.01 ms`).
    - `linalg_qr/N1024`: **`46.76 ms`** (RunMat `2.27 s`, MATLAB `74.99 ms`).

- [x] **P1.3 Fast `single .^ scalar`, zero-copy reductions & L1-tiled DAG elementwise fusion** — `bundle/modules/math`, `bundle/modules/value`, `bundle/src/fusion`, `keelcpp/vmath`
  - `ops_pow.cpp`: Dispatched real scalar powers of `single` arrays (`out .^ single(1.8)`) to parallel AVX2 `keel::vmath::pow_scalar<f32>` (with complex fallback only when negative elements exist for non-integer exponents).
  - `reduce_nan_opts.cpp`, `vecdim.hpp` & `keelcpp/vmath`: Eliminated `x.viewDouble()` copy on `'all'` and contiguous identity-order `vecdim` `sum`/`mean` (`mean(y2, 'all')`, `mean(imgs, [2, 3], 'native')`), and added k-chunk parallel `reduce_sum_mean_bno_inner_gt1`.
  - `bundle/src/fusion` + `compiler`: Added `TreeFusion` L1-tiled (`kTile = 2048`) structural-CSE DAG RPN evaluator (`fused_ewise_tree.cpp`) + straight-line dead-local elementwise coalescing in `compiler_control.cpp`.
  - **Baseline -> Target -> Achieved:**
    - `ewise_fusion_f32/M20`: `132.6 ms` -> `< 50 ms` -> **`14.58 ms`** (MATLAB `60.37 ms`, RunMat `1.94 s`).
    - `ewise_fusion_f64/M20`: `—` -> `< 60 ms` -> **`17.59 ms`** (MATLAB `71.73 ms`, RunMat `2.50 s`).
    - `image_4k_pipeline/B4`: `~463 ms` -> `—` -> **`46.92 ms`** (MATLAB `244.56 ms`, RunMat `4.68 s`).
    - `image_4k_pipeline/B8`: `1005 ms` -> `< 280 ms` -> **`84.45 ms`** (MATLAB `330.94 ms`, RunMat `9.16 s`).

---

## P2 — Direct Sparse Solver `sparse \ rhs` (`90,000 × 90,000` Grid)

- [x] **P2.1 Quotient-Graph AMD + `etree` + Supernodal BLAS-3 Sparse Cholesky & Fast `LU`** — `keelcpp/sparse/src/sparse_factor.cpp`
  - Zero-allocation `O(nnz)` `is_hermitian_or_symmetric` cursor check + `O(nnz)` 2-pass `permute_sym` + `O(1)` diagonal fast-path in `solve_lower`/`solve_upper`.
  - Replaced explicit-clique `sym_min_degree_order` with buffered Quotient-Graph AMD.
  - Added `compute_etree_from_perm`, `compute_etree_postorder`, `SupernodalLlt<T>`, `gemm_lower_panel_sub` (`4×4` FMA panel update), direct supernodal Cholesky solve without CSC unpack, `1×1` `LDL^H` fallback, and `O(N)` counting-sort column ordering in sparse `lu`.
  - **Baseline -> Target -> Achieved (`sparse_poisson_solve`):**
    - `G150 (22,500×22,500)`: `409.3 ms` -> `< 50 ms` -> **`16.89 ms`** (MATLAB `46.65 ms`, RunMat `2.12 s`).
    - `G300 (90,000×90,000)`: `17,722 ms` -> `< 300 ms` -> **`139.16 ms`** (MATLAB CHOLMOD `183.95 ms`, RunMat `15.23 s`).

---

## Phase 2 — Speed Squeeze vs MATLAB R2025b & Structural Refactoring

- [x] **S1. Modular Split of `sparse_factor.cpp`** — `keelcpp/sparse/src/{sparse_factor_internal.h,sparse_amd.cpp,sparse_chol.cpp,sparse_lu_qr.cpp,sparse_factor.cpp}`
  - Decomposed the 2,427-line monolithic direct sparse factorization file into 4 focused translation units plus an internal header while preserving all `keel_enforce_guidelines` checks and `test_sparse` green status.

- [x] **S2. Dense `\`, `chol/N1024` Dynamic Stealing & `gemm_f32` `kKc` Tuning** — `keelcpp/linalg/src/{solve.cpp,symm_syrk_highway.cpp,cholesky_ldl.cpp,blas3_microkernels_inl.h}`, `keelcpp/linalg/include/keel/linalg/lapack_solve.h`, `bundle/modules/linalg/src/matrix_arith.cpp`
  - Unified duplicate `squareSolve` / `la_solve_impl` paths behind `la_solve_square_common` / `la_solve_square_ieee`, switched general square dense `\` (`mldivide`) to blocked multithreaded `lu_factor` (with singular IEEE `dgesv` fallback), added atomic dynamic macro-tile stealing + tuned MT thresholds and `nb` in `symm_syrk_highway.cpp` / `cholesky_ldl.cpp`, and set `GemmBlocking<f32>::kKc = 512`.
  - **Before -> Achieved (`XL`):**
    - `linalg_backslash/N1024`: `101.24 ms` -> **`11.84 ms`** (beats MATLAB `25.95 ms` by **2.2x**, RunMat `1.04 s`).
    - `linalg_chol/N1024`: `5.98 ms` -> **`5.30 ms`** (isolated `xl06`: `2.57 ms` / `min=2.38 ms`; MATLAB `2.32 ms`, RunMat `712.20 ms`).
    - `gemm_f32/N2048`: `19.93 ms` (isolated `xl05`: `19.57 ms` / `min=15.51 ms`; MATLAB `17.21 ms`).

- [x] **S3. Mixed-Precision `TreeFusion` & Straight-Line Elementwise Coalescing** — `bundle/src/fusion/{fused_ewise_tree.cpp,fused_rules_expr.hpp,fused_rules_stage3.cpp}`, `bundle/modules/numkit/src/compiler/compiler_control.cpp`
  - Extended `TreeFusion` with `Mod`/`Rem`/`Floor`/`Ceil`/`Round`/`Fix`/`CastSingle`/`CastDouble` opcodes, `litIsSingle`, alias-safe in-place L1 writeback, and `executeTreeMixed` for single/double mixed expressions (`monte_carlo_gbm`), widened coalescing (`maxEnd = idx + 15u`, `budget = 320u`), and stripped trivial section banners.
  - **Before -> Achieved (`monte_carlo_gbm`):**
    - `M250k_T64`: `393.53 ms` -> **`35.31 ms`** (beats MATLAB `200.86 ms` by **5.7x**, RunMat `2.88 s`).
    - `M1M_T64`: `573.70 ms` -> **`124.57 ms`** (beats MATLAB `549.53 ms` by **4.4x**, RunMat `17.13 s`).

- [x] **S4. Zero-Allocation VM Call Frames, MRU Dispatch Caches & `O(1)` Tiered JIT** — `bundle/modules/numkit/src/compiler/{bytecode.hpp,bytecode.cpp,compiler_call_args.cpp}`, `bundle/modules/numkit/include/numkit/core/engine.hpp`, `bundle/modules/numkit/src/vm/{vm.hpp,vm.cpp,vm_frame.cpp,vm_frame_call.cpp,vm_helpers_calls.cpp,vm_helpers_method.cpp}`, `bundle/modules/codegen/src/jit.cpp`
  - Added cached `BytecodeChunk::sourceFingerprint()` (`O(1)` atomic FNV-1a), `isAnonymous` bypass, `Engine::TieredJitFastHook`, stack `keyBuf[256]` + compact type signature + cached `aotAvailable` + `DispatchSlot::diskChecked` + `!v.isSparse()` dense guard (`isSupportedDenseConcreteValue`) in `jit.cpp`.
  - Eliminated heap allocations in `pushCallFrame`, `dispatchFuncHandle_`, `execCallMethod(Multi)`, and `execCallNamedMultiSpan`; added `packCsl` + `callReentrant` Tiered JIT support, 1-entry `chunkCallCache_` pointer cache, and 4-slot MRU handle/method caches.
  - **Before -> Achieved (`core_perf`):**
    - `local_fn_call` (`S/M/L`): `13.98 ms / 82.56 ms / 932.43 ms` -> **`0.24 us / 2.64 us / 0.026 ms`** (**~5.6x–6.2x faster than MATLAB** `1.49 us / 0.015 ms / 0.145 ms`).
    - `anon_closure_call` (`S/M/L`): `16.46 ms / 149.80 ms / 1.12 s` -> **`0.076 ms / 0.762 ms / 7.52 ms`** (**150x–216x speedup**).
    - `feval_indirect` (`S/M/L`): `0.604 ms / 5.90 ms / 48.65 ms` -> **`0.286 ms / 2.79 ms / 22.30 ms`**.
    - `classdef_handle_method` (`S/M/L`): `0.217 ms / 2.23 ms / 17.87 ms` -> **`0.134 ms / 1.46 ms / 11.09 ms`**.

---

## Phase 3 — AOT/JIT ABI v3, Microbench Speedups & 5-Axis API Parity Polish

- [x] **S5. Tiered JIT ABI v3, Integer Induction, Symbolic BCE & Raw Pointer Hoisting** — `bundle/modules/codegen/src/*`, `bundle/modules/numkit/src/vm/*`
  - Added ABI v3 scalar/matrix induction, symbolic bounds-check elimination, and raw data-pointer hoisting in Tiered JIT / AOT C++17 codegen.
  - **Achieved (`04_aot_kernels.json`):** `8/8` `numkit-aot` pure-compute wins vs MATLAB R2025b (`0.148 ms–2.44 ms`, **`14607.5x`** geomean speedup vs `runmat-cpu`; Stage-6 VM+JIT `0.167 ms–1.97 ms`, **`16108.8x`** vs `runmat-cpu`).

- [x] **S6. Microbenchmark Speedups (`sortrows`, `unique`, `medfilt2`, `imdilate`, `feval`)**
  - `bundle/modules/value/src/value_tensor_sortrows.cpp`: multi-pass LSD `keel::radix_sort_by_key<keel::u64, keel::usize>` + `Limits<u64>::kMax` NaN keys + parallel encode/gather -> `sortrows_2d` (`131072x2` `L`) **`2.88 ms`** (beats MATLAB `4.85 ms`, **12.04x** vs RunMat `34.68 ms`).
  - `stemcpp/stats/src/setops.cpp` & `bundle/modules/math/src/sets.cpp`: radix sort + linear dedup double fast path -> `unique_1d` (`L`) **`6.35 ms`** (`1.65x` vs RunMat `10.44 ms`).
  - `stemcpp/image/src/filter.cpp` (`med9` / `med9_u8`) & `stemcpp/image/src/morph.cpp` (`morph_van_herk_tiled`): L2-tiled multithreaded fast paths -> `medfilt2_3x3` (`768x768`) **`2.43 ms`** (beats MATLAB `5.26 ms`), `imdilate_disk` (`1024x1024`) **`4.32 ms`**.
  - `bundle/modules/numkit/src/vm/{vm.hpp,vm_helpers_calls.cpp,vm_helpers_method.cpp}`: `CallCacheEntry::isFeval` inline cache for unshadowed `feval(fh, ...)` -> `feval_indirect` (`S/M/L`) `0.604 ms / 5.90 ms / 48.65 ms` -> **`0.075 ms / 0.584 ms / 4.96 ms`** (`~8x–10x` speedup).

- [x] **S7. 5-Axis API Conformance Polish (`0` Runtime Errors across 10,404 Probes)**
  - `bundle/modules/numkit/src/lang/env_process.cpp`: aligned `nargchk` struct error identifiers (`MATLAB:nargchk:*`), bringing `core/m20` to `250/250 (100.0%)`.
  - `bundle/modules/image/src/contrast.cpp`: implemented indexed colormap `histeq(X, cmap, [hgram])` form (`0` runtime errors across all `10,404` probes).
  - `bundle/modules/image/src/illum.cpp` & `stemcpp/image/src/features.cpp`: routed `illumpca` non-`SINGLE` inputs through `f64` and fixed `edge` `Vertical`/`Horizontal` directional thinning.
  - `stemcpp/stats/src/robust_canon.cpp`: tightened `normal_range_*`, `studentized_range_*`, and `studentized_range_inv` (`16` Gauss-Legendre panels + `80`-step `1e-14` bisection) -> `multcompare` probes pass at `< 1e-11`.
  - **Achieved (`02_api_parity.json`):** `10,340/10,404 (99.4%)`, `1,784/1,816` full-signature functions, **`error = 0`**.

---

## Final Results Summary (NumKit vs RunMat v0.7.4 & MATLAB R2025b)

| Metric | NumKit Before | NumKit After | RunMat v0.7.4 | MATLAB R2025b |
|---|---:|---:|---:|---:|
| Conformance (`168` cases) | `167/168 (99.4%)` | **`168/168 (100.0%)`** | `88/168 (52.4%)` | Reference |
| 5-Axis API Parity (`10,404` probes) | `10,338/10,404 (99.4%)` | **`10,340/10,404 (99.4%)`** (`1,784/1,816` full, `error=0`) | `5,761/10,404 (55.4%)` | Reference |
| Core Micro (`S/M/L` geomean vs RunMat) | `42/42` ops | **`73.82x / 29.37x / 29.49x`** (`6.29 s` wall vs MATLAB `10.41 s`) | `35/42` ops (`339.19 s`) | `42/42` ops (`10.41 s`) |
| Toolbox Micro (`S/M/L` geomean vs RunMat) | `27/27` ops | **`12.98x / 7.07x / 6.38x`** (`7.23 s` wall) | `10/27` ops (`364.43 s`) | `27/27` ops (`20.94 s`) |
| AOT Kernels (`numkit build`) | `6/8` kernels | **`8/8` (`14607.5x` vs RunMat; VM+JIT `16108.8x`; `8/8` vs MATLAB)** | `compile_error` (`hdf5.lib`) | `8/8` JIT |
| XL Workloads (`21` pts) | `—` | **`18/21` median wins, `20/21` min wins (`21/21` vs RunMat)** | `0/21` overall wins | `3/21` median wins |
