# Pillar 1: Language, VM, OOP, Numerical & Workflow Conformance

Evaluated **174** end-to-end clean-room cases against committed **MATLAB R2025b** ground-truth snapshots.

## Summary by Engine

| Engine | Passed | Total | Pass % | Value/Shape Mismatch | Syntax/Compile Error | Runtime Error | Timeout/Crash | Wall (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `numkit` | **174** | 174 | **100.0%** | 0 | 0 | 0 | 0 | 15.95 |
| `runmat-cpu` | **90** | 174 | **51.7%** | 19 | 6 | 59 | 0 | 40.44 |
| `runmat-gpu` | **22** | 39 | **56.4%** | 4 | 0 | 13 | 0 | 49.85 |

## Core MATLAB Only Subtotal (Suites `01`–`08` + `10_core_workflows`, Zero Domain Toolboxes)

| Engine | Passed | Total | Pass % | Value/Shape Mismatch | Syntax/Compile Error | Runtime Error | Timeout/Crash |
|---|---:|---:|---:|---:|---:|---:|---:|
| `numkit` | **156** | 156 | **100.0%** | 0 | 0 | 0 | 0 |
| `runmat-cpu` | **89** | 156 | **57.1%** | 19 | 6 | 42 | 0 |
| `runmat-gpu` | **22** | 39 | **56.4%** | 4 | 0 | 13 | 0 |

## Breakdown by Suite

| Suite | Cases | `numkit` | `runmat-cpu` | `runmat-gpu` |
|---|---:|---:|---:|---:|
| `01_syntax` | 29 | 29/29 (100%) | 20/29 (69%) | — |
| `02_types` | 15 | 15/15 (100%) | 8/15 (53%) | — |
| `03_indexing` | 15 | 15/15 (100%) | 11/15 (73%) | — |
| `04_functions_vm` | 22 | 22/22 (100%) | 13/22 (59%) | — |
| `05_oop_modules` | 21 | 21/21 (100%) | 9/21 (43%) | — |
| `06_linalg_num` | 21 | 21/21 (100%) | 9/21 (43%) | 9/21 (43%) |
| `07_kernels` | 12 | 12/12 (100%) | 11/12 (92%) | 11/12 (92%) |
| `08_io_text_data` | 15 | 15/15 (100%) | 6/15 (40%) | — |
| `09_workflows` | 18 | 18/18 (100%) | 1/18 (6%) | — |
| `10_core_workflows` | 6 | 6/6 (100%) | 2/6 (33%) | 2/6 (33%) |

## Non-Passing Cases: `numkit` (0)

All cases passed!

## Non-Passing Cases: `runmat-cpu` (84)

| Case | Expect | Category | Detail |
|---|---|---|---|
| `01_syntax/block_comments_nesting_and_line_trap` | `ok` | `runtime_error` | exit=0 |
| `01_syntax/command_vs_expr_syntax` | `ok` | `runtime_error` | 6 / out_cmd_args = ans; / / ^^^^^^^^^^^^^^^^^^ / callstack: / command_vs_expr_syntax.m @ command_vs_expr_syntax.m:6:1 |
| `01_syntax/complex_literals_vs_shadowed_ij` | `ok` | `mismatch` | out_zero_imag_isreal[1]: expected True, got False; out_zero_imag_val: serialization error (malformed complex pair at 0: '__SO_VARS_OK__') |
| `01_syntax/contextual_keywords_as_vars` | `ok` | `syntax_or_compile_error` | id: RunMat:SyntaxError / --> contextual_keywords_as_vars.m:9:1 / 9 / arguments = properties(end) - events; / / ^ |
| `01_syntax/name_Equals_value_call_syntax` | `ok` | `mismatch` | out_matches_classic[1]: expected True, got False |
| `01_syntax/negative/classdef_after_stmt` | `parse-error` | `syntax_or_compile_error` | expected parse-error, but engine exited 0 |
| `01_syntax/negative/unclosed_block_comment` | `parse-error` | `syntax_or_compile_error` | expected parse-error, but engine exited 0 |
| `01_syntax/operator_precedence_matrix` | `ok` | `runtime_error` | 19 / out_colon_rel   = (1:4 == 2);             % [false, true, false, false] / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / operator_preced |
| `01_syntax/transpose_and_quote_chains` | `ok` | `syntax_or_compile_error` | id: RunMat:SyntaxError / --> transpose_and_quote_chains.m:8:20 / 8 / out_real_dbl_t = R''; / /                    ^ |
| `02_types/complex_branch_cuts_and_zeros` | `ok` | `mismatch` | out_isreal_cancelled[1]: expected True, got False; out_log_neg1: complex flag mismatch (expected True, got False); missing var 'out_pow_half |
| `02_types/datetime_duration_categorical_core` | `ok` | `runtime_error` | 41 / out_counts     = countcats(c); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / datetime_duration_categorical_core.m @ datetime_duratio |
| `02_types/logical_ops_and_shortcircuit_errors` | `ok` | `mismatch` | out_err_elem_and_nan[1]: expected True, got False; out_err_empty_sc_and[1]: expected True, got False; out_err_nonscalar_sc_and[1]: expected  |
| `02_types/single_mixed_precision` | `ok` | `mismatch` | out_cplx_prod: complex flag mismatch (expected True, got False); missing var 'out_eps_single' |
| `02_types/sparse_creation_and_ops` | `ok` | `runtime_error` | 38 / out_spfun = spfun(@(x) x + 100, S); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / sparse_creation_and_ops.m @ sparse_creation_a |
| `02_types/struct_arrays_and_operations` | `ok` | `runtime_error` | 7 / S = struct('a', {10, 20; 30, 40}, 'b', 99, 'tag', {{'x', 'y'}}); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / c |
| `02_types/table_core_operations` | `ok` | `runtime_error` | 24 / out_brace_all_num = T{:, {'Age', 'Score'}}; / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / table_core_operations.m @ tab |
| `03_indexing/auto_growth_and_fill_values` | `ok` | `runtime_error` | 29 / lg(5) = true; / / ^^^^^^^^^^^^ / callstack: / auto_growth_and_fill_values.m @ auto_growth_and_fill_values.m:29:1 |
| `03_indexing/colon_operator_edge_cases` | `ok` | `runtime_error` | 39 / r_nan1 = 1:NaN; / / ^^^^^^^^^^^^^^ / callstack: / colon_operator_edge_cases.m @ colon_operator_edge_cases.m:39:1 |
| `03_indexing/dynamic_fields_and_chained_indexing` | `ok` | `runtime_error` | error: bytecode operand-stack depth disagrees at control-flow join instruction 296: 1 versus 2 / id: RunMat:CompileError |
| `03_indexing/logical_indexing_growth_and_errors` | `ok` | `runtime_error` | 38 / g([false, false, false, false, true]) = 99; / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / logical_indexing_growth_and_e |
| `04_functions_vm/arguments_block_positional_defaults` | `ok` | `runtime_error` | id: RunMat:FunctionArgumentDefaultUnsupported / --> arguments_block_positional_defaults.m:47:1 / 47 / function vec = dep_defaults(a, b, c) / |
| `04_functions_vm/arguments_block_repeating_and_namevalue` | `ok` | `runtime_error` | id: RunMat:FunctionArgumentValidationUnsupported / --> arguments_block_repeating_and_namevalue.m:63:1 / 63 / function [total, count, vec] =  |
| `04_functions_vm/control_flow_switch_while_break` | `ok` | `mismatch` | out_err_if_nan[1]: expected True, got False; out_nested_loop_trace: size mismatch (expected [1, 3], got [1, 2]) |
| `04_functions_vm/feval_str2func_func2str` | `ok` | `runtime_error` | 20 / out_str2func_anon  = fh_anon([1, 3, 5], [2, 4, 12]); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / feval_str2f |
| `04_functions_vm/multi_assign_lhs_evaluation_order` | `ok` | `mismatch` | out_dep_arr[1]: expected 0, got 77 (diff=7.700e+01, tol=1.0e-11); out_dep_arr[3]: expected 77, got 0 (diff=7.700e+01, tol=1.0e-11); out_repe |
| `04_functions_vm/oncleanup_raii_normal_and_throw` | `ok` | `mismatch` | missing var 'out_caught_id'; missing var 'out_log'; missing var 'out_normal_val' |
| `04_functions_vm/persistent_and_global_scoping` | `ok` | `mismatch` | missing var 'out_global_sum'; missing var 'out_global_vec'; missing var 'out_persistent_seq'; missing var 'out_shadow_local' |
| `04_functions_vm/shortcircuit_if_vs_expr` | `ok` | `runtime_error` | /     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / shortcircuit_if_vs_expr.m @ shortcircuit_if_ |
| `04_functions_vm/varargin_varargout_forwarding` | `ok` | `runtime_error` | id: RunMat:CompileError / --> varargin_varargout_forwarding.m:43:9 / 43 /         [varargout{1:nargout}] = inner_stats(varargin{:}); / /     |
| `05_oop_modules/abstract_and_sealed_classes` | `ok` | `runtime_error` | 1 / % @tags: classdef, abstract-class, abstract-properties, abstract-methods, sealed-methods / / ^ / callstack: / main.m @ main.m:1:1 |
| `05_oop_modules/custom_subsref_subsasgn_end` | `ok` | `syntax_or_compile_error` | error: project composition failed: failed to parse graph-declared source \\?\C:\Users\User\AppData\Local\Temp\nk_so_c_6vlkkqir\RingBuf.m: Sy |
| `05_oop_modules/enumeration_class_methods` | `ok` | `syntax_or_compile_error` | error: project composition failed: failed to parse graph-declared source \\?\C:\Users\User\AppData\Local\Temp\nk_so_c_z_g8q6wl\SeverityLevel |
| `05_oop_modules/handle_destructor_delete_isvalid` | `ok` | `runtime_error` | 16 / out_vec_valid = isvalid([r1, r2]); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / main.m @ main.m:16:1 |
| `05_oop_modules/introspection_isa_metaclass` | `ok` | `runtime_error` | 27 /     isprop(c, 'Radius'), ... / /     ^^^^^^^^^^^^^^^^^^^ / callstack: / main.m @ main.m:27:5 |
| `05_oop_modules/isequal_isequaln_deep_containers` | `ok` | `mismatch` | out_value_objs[1]: expected True, got False; out_value_objs[4]: expected True, got False; out_value_objs[5]: expected True, got False |
| `05_oop_modules/legacy_at_folder_class` | `ok` | `runtime_error` | 5 / p0 = LegacyPoly(); / / ^^^^^^^^^^^^^^^^^ / callstack: / main.m @ main.m:5:1 |
| `05_oop_modules/object_arrays_and_csl_props` | `ok` | `runtime_error` | 26 / grown(3) = SensorSample(30, 9.75, 'tail'); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / main.m @ main.m:26:1 |
| `05_oop_modules/operator_overloading_dual` | `ok` | `runtime_error` | 24 / gx = ((3 - DualNum(xv, 1)) * (DualNum(yv, 0) ^ 2)) / (DualNum(xv, 1) + 2) + (2 ^ DualNum(xv, 1)); / /                                   |
| `05_oop_modules/property_attributes_and_access` | `ok` | `runtime_error` | 6 / out_const = [VaultItem.SCHEMA_VER, VaultItem.FEE_BP, v_def.SCHEMA_VER]; / /                                                      ^^^^^^^ |
| `05_oop_modules/static_methods_and_factories` | `ok` | `runtime_error` | 7 / I_inst = R.identity(); / / ^^^^^^^^^^^^^^^^^^^^^ / callstack: / main.m @ main.m:7:1 |
| `05_oop_modules/value_vs_handle_inherit` | `ok` | `runtime_error` | /                                                                    ^^^^^^^ / callstack: / main.m @ main.m:5:1 / SubVal.SubVal @ SubVal.m:7 |
| `06_linalg_num/backslash_special_structures` | `ok` | `runtime_error` | 45 / yt = bt' / Ts'; / / ^^^^^^^^^^^^^^ / callstack: / backslash_special_structures.m @ backslash_special_structures.m:45:1 |
| `06_linalg_num/complex_factorizations_backslash` | `ok` | `mismatch` | out_chol_diag: complex flag mismatch (expected False, got True) |
| `06_linalg_num/gsvd_reconstruction_identities` | `ok` | `runtime_error` | 19 / sigma = gsvd(A, B); / / ^^^^^^^^^^^^^^^^^^ / callstack: / gsvd_reconstruction_identities.m @ gsvd_reconstruction_identities.m:19:1 |
| `06_linalg_num/kron_null_orth_and_norms` | `ok` | `runtime_error` | 38 / Q = orth(M); / / ^^^^^^^^^^^ / callstack: / kron_null_orth_and_norms.m @ kron_null_orth_and_norms.m:38:1 |
| `06_linalg_num/matrix_expm_logm_sqrtm` | `ok` | `runtime_error` | 14 / EA = expm(A); / / ^^^^^^^^^^^^ / callstack: / matrix_expm_logm_sqrtm.m @ matrix_expm_logm_sqrtm.m:14:1 |
| `06_linalg_num/ode23_and_ode15s_stiff_decay` | `ok` | `runtime_error` | 22 /     Y23_exact_g(k, :) = (expm(A * t_grid(k)) * y0_lin)'; / /                          ^^^^^^^^^^^^^^^^^^^ / callstack: / ode23_and_ode1 |
| `06_linalg_num/ode45_harmonic_and_events` | `ok` | `runtime_error` | 11 / opts_nonterm = odeset('RelTol', 1e-9, 'AbsTol', 1e-12, 'Events', @zero_cross_nonterm); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |
| `06_linalg_num/qr_pivoting_and_chol_two_output` | `ok` | `runtime_error` | 80 /     norm(R_bad' * R_bad - IndefMat(1:flag_bad-1, 1:flag_bad-1), 'fro') < 1e-14 ... / /          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |
| `06_linalg_num/rootfinding_and_1d_min_core` | `ok` | `mismatch` | out_inv_ok[4]: expected True, got False; out_xmin[1]: expected 1.249997498966665, got 1.250034668418233 (diff=3.717e-05, tol=1.0e-08) |
| `06_linalg_num/special_functions_identities` | `ok` | `runtime_error` | 17 / beta_ab = beta(a, b); / / ^^^^^^^^^^^^^^^^^^^^ / callstack: / special_functions_identities.m @ special_functions_identities.m:17:1 |
| `06_linalg_num/vandermonde_and_companion_roots` | `ok` | `runtime_error` | 11 / V = vander(x); / / ^^^^^^^^^^^^^ / callstack: / vandermonde_and_companion_roots.m @ vandermonde_and_companion_roots.m:11:1 |
| `06_linalg_num/wilkinson_and_rosser_symmetric_eig` | `ok` | `mismatch` | out_inv_ok[3]: expected True, got False; out_inv_ok[6]: expected True, got False |
| `07_kernels/pagerank_power_iter` | `ok` | `runtime_error` | 26 / deg = full(sum(A, 1)); / /            ^^^^^^^^^ / callstack: / pagerank_power_iter.m @ pagerank_power_iter.m:26:12 |
| `08_io_text_data/ascii_save_load_roundtrip` | `ok` | `runtime_error` | error: save: unsupported option '-ascii' / id: MATLAB:save:InvalidOption / callstack: / ascii_save_load_roundtrip.m @ ascii_save_load_roundt |
| `08_io_text_data/base_conversions_swapbytes_typecast` | `ok` | `runtime_error` | 16 / out_d2base36 = dec2base(1295, 36); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / base_conversions_swapbytes_typecast.m @ base_co |
| `08_io_text_data/binary_file_io_fseek_ftell` | `ok` | `runtime_error` | error: Undefined function: ftell / id: MATLAB:UndefinedFunction / callstack: / binary_file_io_fseek_ftell.m @ binary_file_io_fseek_ftell.m:1 |
| `08_io_text_data/find_k_first_last_and_nonzeros` | `ok` | `mismatch` | out_row_c: size mismatch (expected [1, 3], got [3, 1]); out_row_r: size mismatch (expected [1, 3], got [3, 1]); out_row_v: size mismatch (ex |
| `08_io_text_data/histcounts_and_discretize_edges` | `ok` | `mismatch` | out_cdf[1]: expected 0.2727272727272727, got 0.375 (diff=1.023e-01, tol=1.0e-11); out_cdf[2]: expected 0.4545454545454545, got 0.625 (diff=1 |
| `08_io_text_data/regexp_tokens_named_and_split` | `ok` | `mismatch` | out_icase_matches{1}: class mismatch (expected char, got string); out_icase_matches{2}: class mismatch (expected char, got string); out_icas |
| `08_io_text_data/regexprep_backrefs_and_arrays` | `ok` | `mismatch` | out_cellstr{1}: class mismatch (expected char, got string); out_cellstr{2}: class mismatch (expected char, got string); out_cellstr{3}: clas |
| `08_io_text_data/sprintf_cyclic_and_formatting` | `ok` | `runtime_error` | 9 / out_cyc_partial = sprintf('(%d,%d)', [1, 2, 3]); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / sprintf_cyclic_and_f |
| `08_io_text_data/sscanf_and_textscan_parsing` | `ok` | `mismatch` | out_ts_names{1}: class mismatch (expected char, got string); out_ts_names{2}: class mismatch (expected char, got string); out_ts_names{3}: c |
| `09_workflows/wf01_signal_multirate_iir_spectral` | `ok` | `runtime_error` | 21 / [n_ord, Wn] = ellipord(Wp, Ws, 0.5, 55); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf01_signal_multirate_iir_spectral. |
| `09_workflows/wf02_signal_stft_hilbert_ar_envelope` | `ok` | `runtime_error` | 28 / out_cola_ok = iscola(win, noverlap); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf02_signal_stft_hilbert_ar_envelope.m @ wf |
| `09_workflows/wf03_stats_glm_ridge_hypothesis_pipeline` | `ok` | `runtime_error` | 15 / [Xz, mu_x, sig_x] = zscore([x1, x2, x3]); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf03_stats_glm_ridge_hypothesis_p |
| `09_workflows/wf04_stats_pca_clustering_spline_fit` | `ok` | `runtime_error` | 32 / out_cophenet = cophenet(Z_tree, D_vec); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf04_stats_pca_clustering_spline_fit. |
| `09_workflows/wf05_image_morphology_watershed_props` | `ok` | `runtime_error` | 26 / img_med = medfilt2(img_u8, [3, 3], 'symmetric'); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf05_image_morpholo |
| `09_workflows/wf06_image_color_edges_hough_radon` | `ok` | `runtime_error` | 29 / smooth = imgaussfilt(gray, 0.8); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf06_image_color_edges_hough_radon.m @ wf06_image_c |
| `09_workflows/wf07_comm_qam_conv_viterbi_link` | `ok` | `runtime_error` | 14 / trellis = poly2trellis(7, [171, 133]); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf07_comm_qam_conv_viterbi_link.m @ wf0 |
| `09_workflows/wf08_comm_ofdm_hamming_huffman` | `ok` | `runtime_error` | 12 / [dict, avglen] = huffmandict(1:4, p_sym); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf08_comm_ofdm_hamming_huffman.m  |
| `09_workflows/wf09_control_lqr_observer_closedloop` | `ok` | `runtime_error` | 19 / out_ol_stable = isstable(sys_ol); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf09_control_lqr_observer_closedloop.m @ wf09_con |
| `09_workflows/wf10_control_c2d_dlqr_kalman_margins` | `ok` | `runtime_error` | 13 / C_comp  = zpk(-1.5, -6.0, 3.0); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf10_control_c2d_dlqr_kalman_margins.m @ wf10_control |
| `09_workflows/wf11_wavelet_multilevel_1d_2d_denoise` | `ok` | `runtime_error` | 16 / [C, L] = wavedec(x_noisy, 4, 'sym4'); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf11_wavelet_multilevel_1d_2d_denoise.m @ |
| `09_workflows/wf12_wavelet_packets_cwt_ridge` | `ok` | `runtime_error` | 20 / T_wp = wpdec(x_chirp, 3, 'db4'); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf12_wavelet_packets_cwt_ridge.m @ wf12_wavelet_pac |
| `09_workflows/wf13_audio_mfcc_mel_pitch_pipeline` | `ok` | `runtime_error` | 19 / out_mel_rt_err  = max(abs(mel2hz(hz2mel(f_grid)) - f_grid)); / /                                  ^^^^^^^^^^^^^^ / callstack: / wf13_au |
| `09_workflows/wf15_optim_fmincon_rosenbrock_kkt` | `ok` | `runtime_error` | 34 / kkt_stationarity = grad_f_star + lam_sqp.ineqnonlin(1) * (2.0 * x_sqp); / /                                  ^^^^^^^^^^^^^^^^^^^^^ / ca |
| `09_workflows/wf16_cas_calculus_transforms_ode` | `ok` | `runtime_error` | 14 / pf = partfrac(rat_f, x); / / ^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf16_cas_calculus_transforms_ode.m @ wf16_cas_calculus_transforms_o |
| `09_workflows/wf17_cas_vector_calc_codegen_optim` | `ok` | `runtime_error` | 14 / G_phi = gradient(phi, [x, y, z]); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf17_cas_vector_calc_codegen_optim.m @ wf17_cas_v |
| `09_workflows/wf18_cross_toolbox_radar_sonar_chain` | `ok` | `runtime_error` | 17 / code_up     = rectpulse(barker_sym, 10); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / callstack: / wf18_cross_toolbox_radar_sonar_chai |
| ... | ... | ... | (4 more omitted; see `results/01_conformance.json`) |

## Non-Passing Cases: `runmat-gpu` (17)

| Case | Expect | Category | Detail |
|---|---|---|---|
| `06_linalg_num/backslash_special_structures` | `ok` | `runtime_error` | 45 / yt = bt' / Ts'; / / ^^^^^^^^^^^^^^ / callstack: / backslash_special_structures.m @ backslash_special_structures.m:45:1 |
| `06_linalg_num/complex_factorizations_backslash` | `ok` | `mismatch` | out_chol_diag: complex flag mismatch (expected False, got True) |
| `06_linalg_num/gsvd_reconstruction_identities` | `ok` | `runtime_error` | 19 / sigma = gsvd(A, B); / / ^^^^^^^^^^^^^^^^^^ / callstack: / gsvd_reconstruction_identities.m @ gsvd_reconstruction_identities.m:19:1 |
| `06_linalg_num/kron_null_orth_and_norms` | `ok` | `runtime_error` | 38 / Q = orth(M); / / ^^^^^^^^^^^ / callstack: / kron_null_orth_and_norms.m @ kron_null_orth_and_norms.m:38:1 |
| `06_linalg_num/matrix_expm_logm_sqrtm` | `ok` | `runtime_error` | 14 / EA = expm(A); / / ^^^^^^^^^^^^ / callstack: / matrix_expm_logm_sqrtm.m @ matrix_expm_logm_sqrtm.m:14:1 |
| `06_linalg_num/ode23_and_ode15s_stiff_decay` | `ok` | `runtime_error` | 22 /     Y23_exact_g(k, :) = (expm(A * t_grid(k)) * y0_lin)'; / /                          ^^^^^^^^^^^^^^^^^^^ / callstack: / ode23_and_ode1 |
| `06_linalg_num/ode45_harmonic_and_events` | `ok` | `runtime_error` | 11 / opts_nonterm = odeset('RelTol', 1e-9, 'AbsTol', 1e-12, 'Events', @zero_cross_nonterm); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |
| `06_linalg_num/qr_pivoting_and_chol_two_output` | `ok` | `runtime_error` | 80 /     norm(R_bad' * R_bad - IndefMat(1:flag_bad-1, 1:flag_bad-1), 'fro') < 1e-14 ... / /          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |
| `06_linalg_num/rootfinding_and_1d_min_core` | `ok` | `mismatch` | out_inv_ok[4]: expected True, got False; out_xmin[1]: expected 1.249997498966665, got 1.250034668418233 (diff=3.717e-05, tol=1.0e-08) |
| `06_linalg_num/special_functions_identities` | `ok` | `runtime_error` | 17 / beta_ab = beta(a, b); / / ^^^^^^^^^^^^^^^^^^^^ / callstack: / special_functions_identities.m @ special_functions_identities.m:17:1 |
| `06_linalg_num/vandermonde_and_companion_roots` | `ok` | `runtime_error` | 11 / V = vander(x); / / ^^^^^^^^^^^^^ / callstack: / vandermonde_and_companion_roots.m @ vandermonde_and_companion_roots.m:11:1 |
| `06_linalg_num/wilkinson_and_rosser_symmetric_eig` | `ok` | `mismatch` | out_inv_ok[3]: expected True, got False; out_inv_ok[6]: expected True, got False |
| `07_kernels/pagerank_power_iter` | `ok` | `runtime_error` | 26 / deg = full(sum(A, 1)); / /            ^^^^^^^^^ / callstack: / pagerank_power_iter.m @ pagerank_power_iter.m:26:12 |
| `10_core_workflows/cwf01_ode45_bouncing_ball_events` | `ok` | `runtime_error` | 9 / opts = odeset('RelTol', 1e-9, 'AbsTol', 1e-11, 'MaxStep', 0.02, 'Events', @ground_event); / / ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ |
| `10_core_workflows/cwf03_gauss_newton_exp_decay_fit` | `ok` | `mismatch` | out_fminbnd_diff[1]: expected 2.359757701242415e-06, got 4.398535233551826e-05 (diff=4.163e-05, tol=1.0e-07) |
| `10_core_workflows/cwf05_pagerank_and_spectral_graph` | `ok` | `runtime_error` | 26 / deg = full(sum(A, 1)); / /            ^^^^^^^^^ / callstack: / cwf05_pagerank_and_spectral_graph.m @ cwf05_pagerank_and_spectral_graph. |
| `10_core_workflows/cwf06_oop_event_sim_raii_pipeline` | `ok` | `runtime_error` | 11 / out_proto_vers = [SimChannel.PROTOCOL_VER, ch1.PROTOCOL_VER, pair(1).Id, pair(2).Id]; / /                                            ^^ |
