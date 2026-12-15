# Pillar 4: AOT & Algorithmic Compute Kernels

8 self-contained pure-`.m` numerical kernels (scalar loops, data-dependent branching, FDTD, 2D SOR, N-body, RK4, Viterbi DP, Householder QR).
Compares `numkit` (VM + Stage-6 Tiered JIT), `numkit build` (standalone unboxed C++17 AOT), `runmat-cpu` (VM + Cranelift JIT), `runmat compile`, and MATLAB R2025b JIT.

| Kernel | `numkit` (VM+JIT) | `numkit build` Pure | `numkit build` Bin | `runmat-cpu` (JIT) | `runmat compile` | `matlab` R2025b | `numkit` vs `runmat` |
|---|---:|---:|---:|---:|---|---:|---:|
| `k01_scalar_harmonic` | 1.71 ms | 9.83 ms | 10.0 KB | 12.38 s | `compile_error` | 4.75 ms | **7247.5x** |
| `k02_mandelbrot` | 2.84 ms | 10.80 ms | 10.5 KB | 17.15 s | `compile_error` | 2.68 ms | **6031.9x** |
| `k03_fdtd_1d` | 10.94 ms | 21.30 ms | 17.5 KB | — | `compile_error` | 5.22 ms | — |
| `k04_poisson_2d_sor` | 14.11 ms | 22.87 ms | 17.0 KB | — | `compile_error` | 4.47 ms | — |
| `k05_nbody_symplectic` | 96.23 ms | — | unsupported | 20.37 s | `compile_error` | 4.89 ms | **211.7x** |
| `k06_rk4_lorenz_ensemble` | 0.380 ms | 7.73 ms | 10.5 KB | 2.04 s | `compile_error` | 0.273 ms | **5379.2x** |
| `k07_viterbi_dp` | 3.88 ms | 11.22 ms | 18.0 KB | 8.24 s | `compile_error` | 0.860 ms | **2120.9x** |
| `k08_householder_qr_m` | 15.64 ms | — | unsupported | — | `compile_error` | 1.34 ms | — |

- **Geometric mean speedup (`numkit` VM+JIT vs `runmat-cpu`):** **2539.4x**
- **Geometric mean speedup (`numkit build` pure C++17 AOT vs `runmat-cpu`):** **789.2x**

## Diagnostics & Build Notes

- `k01_scalar_harmonic` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k02_mandelbrot` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k03_fdtd_1d` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k04_poisson_2d_sor` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k05_nbody_symplectic` / `numkit-aot`: `unsupported` — error: codegen emitter: unsupported — indexed write to non-array 'px'
- `k05_nbody_symplectic` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k06_rk4_lorenz_ensemble` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k07_viterbi_dp` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k08_householder_qr_m` / `numkit-aot`: `unsupported` — error: codegen emitter: unsupported — indexed write to non-array 'A'
- `k08_householder_qr_m` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
