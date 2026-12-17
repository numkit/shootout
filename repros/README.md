# Standalone Core MATLAB Repros for RunMat (`0BSD`)

Self-contained **Core MATLAB R2025b** scripts demonstrating correctness, parser/compiler, OOP (`classdef`), Cranelift JIT, `wgpu` GPU, and `runmat compile` gaps on **RunMat** (`v0.7.5` verified on 2026-12-17).

- **No MATLAB install required** (expected MATLAB R2025b values and checksums are embedded in each script).
- **No NumKit install required** (all checks run standalone with `runmat`).
- **Strictly Core MATLAB** (no domain toolboxes used anywhere in `repros/`).

## Quick Run (All 9 Repros at Once)

```bash
# Optional: provision isolated RunMat v0.7.5 into .tools/runmat
python scripts/setup_runmat.py

# Run all repros on RunMat (or point --runmat-exe to your local binary)
python repros/run_repros.py --runmat-exe /path/to/runmat
```

Equivalently: `python shootout.py repro --runmat-exe /path/to/runmat`.

---

## Individual One-Line Repros (Observed on RunMat `v0.7.5`)

| File | Scope | Run Command | RunMat `v0.7.5` Result | Reference (`numkit` / MATLAB R2025b) |
|---|---|---|---|---|
| [`01_core_language_checks.m`](01_core_language_checks.m) | 10 Core MATLAB semantics checks | `runmat --config repros/runmat_cpu.toml run repros/01_core_language_checks.m` | **3/10 PASS** (7 failures: `1:4 == 2` precedence, `1:NaN`, `lg(5)=true`, `isreal((1+2i)-2i)`, cyclic `sprintf`, `[k, arr(k)]` eval order, missing `expm`) | **10/10 PASS** (`151 ms`) |
| [`02_syntax_and_compiler_bugs.m`](02_syntax_and_compiler_bugs.m) | Contextual keywords, `R''`, chained dynamic indexing | `runmat --config repros/runmat_cpu.toml run repros/02_syntax_and_compiler_bugs.m` | **1/3 PASS** (`arguments = 10` unexpected token, `R''` invalid token) | **3/3 PASS** (`41 ms`) |
| [`02b_compiler_varargout.m`](02b_compiler_varargout.m) | `[varargout{1:nargout}] = inner(varargin{:})` | `runmat --config repros/runmat_cpu.toml run repros/02b_compiler_varargout.m` | **`RunMat:CompileError`** (`dynamic output count is not supported for expanded semantic calls`) | **1/1 PASS** (`s=60, c=3`) |
| [`03_oop_classdef_checks.m`](03_oop_classdef_checks.m) | `classdef < handle` (`CounterBox`), `Constant`, `Static`, `isprop`, `isvalid` | `runmat --config repros/runmat_cpu.toml run repros/03_oop_classdef_checks.m` | **0/4 PASS** (instance access to `Constant` prop & `Static` method errors, missing `isprop`, `isvalid([b1, b2])` error) | **4/4 PASS** (`39 ms`) |
| [`04_jit_scalar_loops.m`](04_jit_scalar_loops.m) | Scalar trig, Mandelbrot, $O(N^2)$ N-body loops | `runmat --config repros/runmat_cpu.toml run repros/04_jit_scalar_loops.m` | **timeout (>45s)** | **3/3 PASS** (`57.7 ms` wall; `1.65 ms` / `3.83 ms` / `1.05 ms` compute) |
| [`05_jit_stencil_fdtd.m`](05_jit_stencil_fdtd.m) | 1D FDTD stencil (`N=1600, T=800`) | `runmat --config repros/runmat_cpu.toml run repros/05_jit_stencil_fdtd.m` | **timeout (>45s)** | **1/1 PASS** (`52.5 ms` wall; `8.17 ms` compute) |
| [`06_xl_ewise_and_linalg.m`](06_xl_ewise_and_linalg.m) | `20M` f32 fusion, `1024x1024` GEMM/LU, `2048x2048` 2D FFT | `runmat --config repros/runmat_gpu.toml run repros/06_xl_ewise_and_linalg.m` | CPU `8.34–9.45 s`; `wgpu` GPU **slower** at `13.48–15.11 s` | **4/4 PASS** (`190.5 ms` wall; `27.3 ms` / `17.8 ms` / `17.7 ms` / `7.0 ms` compute) |
| [`07_xl_wgpu_monte_carlo.m`](07_xl_wgpu_monte_carlo.m) | Vectorized LCG Monte Carlo GBM (`M=250k, T=64`) | `runmat --config repros/runmat_gpu.toml run repros/07_xl_wgpu_monte_carlo.m` | CPU `5.23–5.83 s`; `wgpu` GPU **slower** (`9.87 s` wall; up to `65.77 s` kernel) | **1/1 PASS** (`69.5 ms` wall; `75.1 ms` compute) |
| [`08_aot_compile_minimal.m`](08_aot_compile_minimal.m) | Minimal `runmat compile` AOT executable test | `runmat --config repros/runmat_cpu.toml compile repros/08_aot_compile_minimal.m -o aot_min` | **FAIL on stock Windows**: `LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'` | **PASS** (`chk=889.63264407`) |
