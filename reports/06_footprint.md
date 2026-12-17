# Pillar 6: Startup Latency, Peak Memory (RSS) & Distribution Footprint

Measures end-to-end process latency (`cold` first invocation vs `warm` median) and OS-level Peak Working Set / RSS (including child worker process trees such as `matlab -batch`).

## Distribution Size on Disk

| Component | Size |
|---|---:|
| `numkit` standalone executable | **18.19 MB** |
| `numkit build` standalone AOT binary (`cli_startup`) | **10.0 KB** |
| `runmat` executable | **852.22 MB** |
| `runmat` full runtime + AOT toolchain directory | **1198.36 MB** |

## Latency & Peak RSS by Workload

| Workload | Engine | Cold Wall | Warm Wall (Med) | Peak RSS | Note |
|---|---|---:|---:|---:|---|
| `cli_startup` | `numkit` | 229.41 ms | 172.86 ms | 12.07 MB | n=5 |
| `cli_startup` | `numkit-aot` | 25.73 ms | 9.48 ms | 4.56 MB | bin=10.0 KB |
| `cli_startup` | `runmat-cpu` | 313.33 ms | 296.91 ms | 80.19 MB | n=5 |
| `cli_startup` | `runmat-gpu` | 4.51 s | 2.50 s | 833.44 MB | n=2 |
| `cli_startup` | `matlab` | 4.04 s | 4.18 s | 1208.05 MB | n=2 |
| *Scope* | *Minimal CLI hello world (startup + teardown latency)* | | | | |
| `jit_loop_rss` | `numkit` | 223.54 ms | 218.99 ms | 12.22 MB | n=3 |
| `jit_loop_rss` | `numkit-aot` | 23.21 ms | 9.39 ms | 4.63 MB | bin=10.5 KB |
| `jit_loop_rss` | `runmat-cpu` | 43.47 s | 43.47 s | 80.48 MB | n=1 |
| `jit_loop_rss` | `runmat-gpu` | 60.02 s | 60.02 s | 846.74 MB | n=1 |
| `jit_loop_rss` | `matlab` | 4.22 s | 3.66 s | 1200.35 MB | n=2 |
| *Scope* | *Scalar trig harmonic (200k) + Mandelbrot (120x120)* | | | | |
| `tensor_f32_20m` | `numkit` | 208.74 ms | 218.14 ms | 318.9 MB | n=3 |
| `tensor_f32_20m` | `numkit-aot` | — | — | — | `scalar/kernel AOT only` |
| `tensor_f32_20m` | `runmat-cpu` | 2.01 s | 2.02 s | 686.08 MB | n=3 |
| `tensor_f32_20m` | `runmat-gpu` | 3.73 s | 3.89 s | 1666.04 MB | n=3 |
| `tensor_f32_20m` | `matlab` | 3.29 s | 3.61 s | 1199.18 MB | n=2 |
| *Scope* | *20M-element single-precision (80 MB) fused math + reduction* | | | | |
| `linalg_lu_1024` | `numkit` | 208.77 ms | 178.66 ms | 96.46 MB | n=3 |
| `linalg_lu_1024` | `numkit-aot` | — | — | — | `scalar/kernel AOT only` |
| `linalg_lu_1024` | `runmat-cpu` | 872.56 ms | 852.14 ms | 204.78 MB | n=3 |
| `linalg_lu_1024` | `runmat-gpu` | 2.58 s | 2.61 s | 967.54 MB | n=3 |
| `linalg_lu_1024` | `matlab` | 3.67 s | 3.74 s | 1211.16 MB | n=2 |
| *Scope* | *1024x1024 double LU factorization* | | | | |
