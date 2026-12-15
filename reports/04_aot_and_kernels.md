# Pillar 4: AOT & Algorithmic Compute Kernels

8 self-contained pure-`.m` numerical kernels (scalar loops, data-dependent branching, FDTD, 2D SOR, N-body, RK4, Viterbi DP, Householder QR).
Compares `numkit` (VM + Stage-6 Tiered JIT), `numkit build` (standalone unboxed C++17 AOT), `runmat-cpu` (VM + Cranelift JIT), `runmat compile`, and MATLAB R2025b JIT.

| Kernel | `numkit` (VM+JIT) | `numkit build` Pure | `numkit build` Bin | `runmat-cpu` (JIT) | `runmat compile` | `matlab` R2025b | `numkit` vs `runmat` |
|---|---:|---:|---:|---:|---|---:|---:|
| `k01_scalar_harmonic` | 2.93 ms | 2.13 ms | 10.0 KB | 12.38 s | `compile_error` | 4.75 ms | **4230.0x** |
| `k02_mandelbrot` | 2.88 ms | 1.64 ms | 10.5 KB | 17.15 s | `compile_error` | 2.68 ms | **5964.0x** |
| `k03_fdtd_1d` | 7.38 ms | 6.03 ms | 17.5 KB | — | `compile_error` | 5.22 ms | — |
| `k04_poisson_2d_sor` | 7.91 ms | 7.78 ms | 17.0 KB | — | `compile_error` | 4.47 ms | — |
| `k05_nbody_symplectic` | 1.07 ms | 1.11 ms | 21.0 KB | 20.37 s | `compile_error` | 4.89 ms | **18982.1x** |
| `k06_rk4_lorenz_ensemble` | 0.177 ms | 0.368 ms | 10.5 KB | 2.04 s | `compile_error` | 0.273 ms | **11555.6x** |
| `k07_viterbi_dp` | 2.87 ms | 1.41 ms | 18.0 KB | 8.24 s | `compile_error` | 0.860 ms | **2870.9x** |
| `k08_householder_qr_m` | 2.58 ms | 2.68 ms | 18.0 KB | — | `compile_error` | 1.34 ms | — |

- **Geometric mean speedup (`numkit` VM+JIT vs `runmat-cpu`):** **6921.6x**
- **Geometric mean speedup (`numkit build` pure C++17 AOT vs `runmat-cpu`):** **8155.3x**

## Diagnostics & Build Notes

- `k01_scalar_harmonic` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k02_mandelbrot` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k03_fdtd_1d` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k04_poisson_2d_sor` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k05_nbody_symplectic` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k06_rk4_lorenz_ensemble` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k07_viterbi_dp` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
- `k08_householder_qr_m` / `runmat-aot`: `compile_error` — "dbghelp.lib" | "/defaultlib:msvcrt" | LINK : fatal error LNK1181: cannot open input file 'hdf5.lib'
