# Pillar 2: Multi-Domain 5-Axis API Parity Scorecard

Probes isolated MATLAB R2025b API contracts across 10 domains (50 modules, 1,755 functions, 10,404 probes):
- **A**: Positional overloads, `[]` placeholders, `dim` / `vecdim` / `'all'`
- **B**: String/char flags, case-insensitivity, `Name=Value` pairs
- **C**: Multi-output arities (`nargout` = 0..8)
- **D**: Input type & shape polymorphism (`single`, `complex`, `sparse`, `int*`, `logical`, `0x3`, `NaN`)
- **E**: Negative error parity (missing/bad args must error; missing function does NOT count as passing)

## Overall Summary

| Engine | Probes Passed | Pass % | Full-Parity Functions | Any-Pass Functions | Value Mismatches | Missing Fn | Other Errors / Not Run |
|---|---:|---:|---:|---:|---:|---:|---:|
| `numkit` | **10,340 / 10,404** | **99.4%** | 1784 / 1816 | 1816 / 1816 | 64 | 0 | 0 |
| `runmat-cpu` | **5,761 / 10,404** | **55.4%** | 410 / 1816 | 1760 / 1816 | 308 | 3384 | 951 |

## Domain Breakdown

| Domain | `numkit` Probes | `numkit` Full Fns | `runmat-cpu` Probes | `runmat-cpu` Full Fns |
|---|---:|---:|---:|---:|
| `core` | 4484/4486 (100.0%) | 754/756 | 3303/4486 (73.6%) | 325/756 |
| `signal` | 1163/1196 (97.2%) | 224/237 | 399/1196 (33.4%) | 24/237 |
| `stats` | 1935/1951 (99.2%) | 297/304 | 1051/1951 (53.9%) | 41/304 |
| `image` | 857/867 (98.8%) | 235/243 | 298/867 (34.4%) | 9/243 |
| `comm` | 689/689 (100.0%) | 74/74 | 295/689 (42.8%) | 3/74 |
| `control` | 307/308 (99.7%) | 51/52 | 130/308 (42.2%) | 6/52 |
| `wavelet` | 289/289 (100.0%) | 54/54 | 58/289 (20.1%) | 0/54 |
| `audio` | 334/336 (99.4%) | 29/30 | 119/336 (35.4%) | 0/30 |
| `optim` | 56/56 (100.0%) | 9/9 | 40/56 (71.4%) | 1/9 |
| `cas` | 226/226 (100.0%) | 57/57 | 68/226 (30.1%) | 1/57 |

## Breakdown by 5-Axis Dimension

| Axis | `numkit` | `runmat-cpu` |
|---|---:|---:|
| A: Overloads & Dims | 3,205/3,228 (99.3%) | 1,246/3,228 (38.6%) |
| B: Flags, String & NV | 1,686/1,712 (98.5%) | 624/1,712 (36.4%) |
| C: Output Arities (nargout) | 637/649 (98.2%) | 179/649 (27.6%) |
| D: Type & Shape Polymorphism | 1,810/1,813 (99.8%) | 872/1,813 (48.1%) |
| E: Negative Error Parity | 3,002/3,002 (100.0%) | 2,840/3,002 (94.6%) |
