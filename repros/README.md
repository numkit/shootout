# Standalone Core MATLAB Repros for RunMat (`0BSD`)

Self-contained **Core MATLAB R2025b** scripts demonstrating correctness, parser/compiler/bytecode, VM scoping/`onCleanup`, `classdef` OOP, Cranelift JIT, `wgpu` GPU, and `runmat compile` gaps on **RunMat** (`v0.7.5` verified on 2026-12-17).

- **No MATLAB install required** (expected MATLAB R2025b values and checksums are embedded in each script).
- **No NumKit install required** (all checks run standalone with `runmat`).
- **Strictly Core MATLAB** (no domain toolboxes used anywhere in `repros/`).

## Quick Run (All 15 Repros at Once)

```bash
# Optional: provision isolated RunMat v0.7.5 into .tools/runmat
python scripts/setup_runmat.py

# Run all 15 repros on RunMat (or pass --filter 02c,03b for a subset)
python repros/run_repros.py --runmat-exe /path/to/runmat
```

Equivalently: `python shootout.py repro --runmat-exe /path/to/runmat`.

---

## Individual One-Line Repros (Observed on RunMat `v0.7.5`)

| File | Scope | Run Command | RunMat `v0.7.5` Result | Reference (`NumKit 1.0.0` / MATLAB R2025b) |
|---|---|---|---|---|
| [`01_core_language_checks.m`](01_core_language_checks.m) | 10 Core MATLAB semantics checks | `runmat --config repros/runmat_cpu.toml run repros/01_core_language_checks.m` | **3/10 PASS** (`1.08 s`; failures: `1:4 == 2` precedence, `1:NaN`, `lg(5)=true`, `isreal((1+2i)-2i)`, cyclic `sprintf`, `[k, arr(k)]` eval order, missing `expm`) | **10/10 PASS** (`41.2 ms`) |
| [`02_syntax_and_compiler_bugs.m`](02_syntax_and_compiler_bugs.m) | Contextual keywords, `R''`, chained dynamic indexing | `runmat --config repros/runmat_cpu.toml run repros/02_syntax_and_compiler_bugs.m` | **1/3 PASS** (`466 ms`; `arguments = 10` unexpected token, `R''` invalid token) | **3/3 PASS** (`37.9 ms`) |
| [`02b_compiler_varargout.m`](02b_compiler_varargout.m) | `[varargout{1:nargout}] = inner(varargin{:})` | `runmat --config repros/runmat_cpu.toml run repros/02b_compiler_varargout.m` | **`RunMat:CompileError`** (`dynamic output count is not supported for expanded semantic calls`) | **1/1 PASS** (`36.3 ms`) |
| [`02c_compiler_stack_depth.m`](02c_compiler_stack_depth.m) | Deep struct/cell/dyn-field CoW chain + `try/catch` | `runmat --config repros/runmat_cpu.toml run repros/02c_compiler_stack_depth.m` | **`RunMat:CompileError`** (`bytecode operand-stack depth disagrees at control-flow join instruction ...`) | **1/1 PASS** (`31.2 ms`) |
| [`02d_compiler_args_defaults.m`](02d_compiler_args_defaults.m) | `arguments` dependent defaults + `(1,:)` coercion | `runmat --config repros/runmat_cpu.toml run repros/02d_compiler_args_defaults.m` | **`RunMat:FunctionArgumentDefaultUnsupported`** (`unsupported arguments default value; expected literal ...`) | **1/1 PASS** (`27.7 ms`) |
| [`03_oop_classdef_checks.m`](03_oop_classdef_checks.m) | `classdef < handle` (`CounterBox`), `Constant`, `Static`, `isprop`, `isvalid` | `runmat --config repros/runmat_cpu.toml run repros/03_oop_classdef_checks.m` | **0/4 PASS** (`473 ms`; instance `Constant` & `Static` access error, missing `isprop`, `isvalid([b1, b2])` error) | **4/4 PASS** (`22.7 ms`) |
| [`03b_vm_scoping_raii_args.m`](03b_vm_scoping_raii_args.m) | `persistent`, `global`, `onCleanup`, `Name=Value`, `str2func`, `if NaN` / `&&` | `runmat --config repros/runmat_cpu.toml run repros/03b_vm_scoping_raii_args.m` | **2/6 PASS** (`685 ms`; failures: `onCleanup` reachability error, `Name=Value` CSL arity error, `str2func('@(x,y)...')`, no error on `if NaN` / `[true,false] && true`) | **6/6 PASS** (`22.4 ms`) |
| [`03c_core_types_sparse_text.m`](03c_core_types_sparse_text.m) | Branch cuts, `sparse`, `chol` 2-out, `table`, `regexp`, `histcounts`, `fseek`/`ftell` | `runmat --config repros/runmat_cpu.toml run repros/03c_core_types_sparse_text.m` | **3/7 PASS** (`930 ms`; failures: `sum(S, 1)` unsupported `SparseTensor`, `chol` 2-out shape, `regexp` returns `string` vs `char`, missing `fseek`/`ftell`) | **7/7 PASS** (`24.9 ms`) |
| [`04_jit_scalar_loops.m`](04_jit_scalar_loops.m) | Scalar trig, Mandelbrot, $O(N^2)$ N-body loops | `runmat --config repros/runmat_cpu.toml run repros/04_jit_scalar_loops.m` | **timeout (>60s)** | **3/3 PASS** (`30.5 ms` wall; `1.65 ms` / `3.83 ms` / `1.05 ms` compute) |
| [`05_jit_stencil_fdtd.m`](05_jit_stencil_fdtd.m) | 1D FDTD stencil (`N=1600, T=800`) | `runmat --config repros/runmat_cpu.toml run repros/05_jit_stencil_fdtd.m` | **timeout (>60s)** | **1/1 PASS** (`29.7 ms` wall; `8.17 ms` compute) |
| [`06_xl_ewise_and_linalg.m`](06_xl_ewise_and_linalg.m) | `20M` f32 fusion, `1024x1024` GEMM/LU, `2048x2048` 2D FFT | `runmat --config repros/runmat_gpu.toml run repros/06_xl_ewise_and_linalg.m` | CPU `5.38 s`; `wgpu` GPU **slower** at `11.56 s` | **4/4 PASS** (`198.1 ms` wall; `27.3 ms` / `17.8 ms` / `17.7 ms` / `7.0 ms` compute) |
| [`07_xl_wgpu_monte_carlo.m`](07_xl_wgpu_monte_carlo.m) | Vectorized LCG Monte Carlo GBM (`M=250k, T=64`) | `runmat --config repros/runmat_gpu.toml run repros/07_xl_wgpu_monte_carlo.m` | CPU `4.47 s`; `wgpu` GPU **timeout (>60s)** | **1/1 PASS** (`67.8 ms` wall; `75.1 ms` compute) |
| [`07b_xl_pure_f32_gpu_mlp_stencil.m`](07b_xl_pure_f32_gpu_mlp_stencil.m) | Pure `single` (`f32`) 8-layer batched MLP (`1024x512` & `2048x512`, 0 `double`) | `runmat --config repros/runmat_gpu.toml run repros/07b_xl_pure_f32_gpu_mlp_stencil.m` | CPU **2/2 PASS** (`15.41 s` wall); `wgpu` GPU **2/2 PASS** (`19.28 s` wall; warm compute `3.62 s`/`8.98 s` vs CPU `5.05 s`/`9.84 s`) | **2/2 PASS** (`109.0 ms` wall; `19.6 ms` / `31.4 ms` compute) |
| [`07c_xl_4k_image_f32.m`](07c_xl_4k_image_f32.m) | Pure `single` (`f32`) 4K (`2x2160x3840`) image normalization + gamma + MSE | `runmat --config repros/runmat_gpu.toml run repros/07c_xl_4k_image_f32.m` | CPU **1/1 PASS** (`2.42 s`); `wgpu` GPU **`MATLAB:mean:Internal`** (`scalar binary operation requires a losslessly representable F32 control` at line 41) | **1/1 PASS** (`85.0 ms` wall) |
| [`08_aot_compile_minimal.m`](08_aot_compile_minimal.m) | Minimal `runmat compile` AOT executable test | `runmat --config repros/runmat_cpu.toml compile repros/08_aot_compile_minimal.m -o aot_min` | **FAIL on stock Windows**: `LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'` | **PASS** (`chk=889.63264407`, `10.0 KB` binary) |
