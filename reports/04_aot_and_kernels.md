# Pillar 4: AOT & Algorithmic Compute Kernels

8 self-contained pure-`.m` numerical kernels (scalar loops, data-dependent branching, FDTD, 2D SOR, N-body, RK4, Viterbi DP, Householder QR).
Compares `numkit` (VM + Stage-6 Tiered JIT), `numkit build` (standalone unboxed C++17 AOT), `runmat-cpu` (VM + Cranelift JIT), `runmat compile`, and MATLAB R2025b JIT.

| Kernel | `numkit` (VM+JIT) | `numkit build` Pure | `numkit build` Bin | `runmat-cpu` (JIT) | `runmat compile` | `matlab` R2025b | `numkit` vs `runmat` |
|---|---:|---:|---:|---:|---|---:|---:|
| `k01_scalar_harmonic` | 1.53 ms | 1.52 ms | 10.0 KB | 12.38 s | `compile_error` | 4.75 ms | **8108.7x** |
| `k02_mandelbrot` | 1.42 ms | 1.43 ms | 10.5 KB | 17.15 s | `compile_error` | 2.68 ms | **12070.2x** |
| `k03_fdtd_1d` | 0.772 ms | 1.88 ms | 15.5 KB | — | `compile_error` | 5.22 ms | — |
| `k04_poisson_2d_sor` | 1.97 ms | 2.44 ms | 16.0 KB | — | `compile_error` | 4.47 ms | — |
| `k05_nbody_symplectic` | 0.821 ms | 0.695 ms | 19.0 KB | 20.37 s | `compile_error` | 4.89 ms | **24830.5x** |
| `k06_rk4_lorenz_ensemble` | 0.167 ms | 0.148 ms | 10.5 KB | 2.04 s | `compile_error` | 0.273 ms | **12248.4x** |
| `k07_viterbi_dp` | 0.226 ms | 0.489 ms | 17.0 KB | 8.24 s | `compile_error` | 0.860 ms | **36440.7x** |
| `k08_householder_qr_m` | 0.550 ms | 0.413 ms | 17.5 KB | — | `compile_error` | 1.34 ms | — |

- **Geometric mean speedup (`numkit` VM+JIT vs `runmat-cpu`):** **16108.8x**
- **Geometric mean speedup (`numkit build` pure C++17 AOT vs `runmat-cpu`):** **14607.5x**

## Diagnostics & Build Notes

- `k01_scalar_harmonic` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k02_mandelbrot` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k03_fdtd_1d` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k04_poisson_2d_sor` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k05_nbody_symplectic` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k06_rk4_lorenz_ensemble` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k07_viterbi_dp` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k08_householder_qr_m` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
