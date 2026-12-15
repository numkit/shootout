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

## Final Results Summary (NumKit vs RunMat v0.7.4 & MATLAB R2025b)

| Metric | NumKit Before | NumKit After | RunMat v0.7.4 | MATLAB R2025b |
|---|---:|---:|---:|---:|
| Conformance (`168` cases) | `167/168 (99.4%)` | **`168/168 (100.0%)`** | `88/168 (52.4%)` | Reference |
| 5-Axis API Parity (`10,404` probes) | `10,338/10,404 (99.4%)` | **`10,338/10,404 (99.4%)`** | `5,761/10,404 (55.4%)` | Reference |
| Core Micro (`S/M/L` geomean vs RunMat) | `42/42` ops | **`96.23x / 29.50x / 40.31x`** | `35/42` ops | `42/42` ops |
| Toolbox Micro (`S/M/L` geomean vs RunMat) | `27/27` ops | **`14.14x / 7.28x / 6.91x`** | `10/27` ops | `27/27` ops |
| AOT Kernels (`numkit build`) | `6/8` kernels | **`8/8` (`8155.3x` vs RunMat)** | `compile_error` (`hdf5.lib`) | `8/8` JIT |
| XL Workloads (`21` pts) | `—` | **`16/21` wins (`21/21` vs RunMat)** | `0/21` overall wins | `5/21` wins |
