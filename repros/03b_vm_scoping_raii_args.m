% 03b_vm_scoping_raii_args.m — VM scoping, onCleanup RAII, Name=Value, str2func, strict short-circuit
% Uses CounterBox.m in the same folder. Every check uses only standard Core MATLAB.
%
% Run with:
%   runmat --config repros/runmat_cpu.toml run repros/03b_vm_scoping_raii_args.m

passed = 0;
total = 0;

% 1. persistent variable preserves state across calls
total = total + 1;
try
    clear helper_persistent_tick;
    seq = [helper_persistent_tick(), helper_persistent_tick(), helper_persistent_tick()];
    if isequal(seq, [1, 2, 3])
        fprintf('PASS [1] persistent_counter\n'); passed = passed + 1;
    else
        fprintf('FAIL [1] persistent_counter: got [%s]\n', num2str(seq));
    end
catch e
    fprintf('FAIL [1] persistent_counter: %s\n', e.message);
end

% 2. global variable mutation visible in caller
total = total + 1;
try
    global G_REPRO_ACC;
    G_REPRO_ACC = 10;
    helper_global_add(15);
    val = G_REPRO_ACC;
    if val == 25
        fprintf('PASS [2] global_state_sync\n'); passed = passed + 1;
    else
        fprintf('FAIL [2] global_state_sync: got %g\n', val);
    end
catch e
    fprintf('FAIL [2] global_state_sync: %s\n', e.message);
end

% 3. onCleanup LIFO execution on normal return and exception unwinding
total = total + 1;
try
    box = CounterBox(0);
    helper_raii_step(box, false);
    v1 = box.Value;
    caught = false;
    try
        helper_raii_step(box, true);
    catch ME
        caught = strcmp(ME.identifier, 'Repro:Boom');
    end
    v2 = box.Value;
    if v1 == 111 && caught && v2 == 221
        fprintf('PASS [3] oncleanup_lifo_unwind\n'); passed = passed + 1;
    else
        fprintf('FAIL [3] oncleanup_lifo_unwind: v1=%g caught=%d v2=%g\n', v1, caught, v2);
    end
catch e
    fprintf('FAIL [3] oncleanup_lifo_unwind: %s\n', e.message);
end

% 4. Name=Value syntax passes keyword argument names as string scalar in MATLAB R2025b
total = total + 1;
try
    [val, key_cls] = eval('helper_nv_probe(10, Scale=3)');
    if val == 30 && strcmp(key_cls, 'string')
        fprintf('PASS [4] name_eq_value_lowering\n'); passed = passed + 1;
    else
        fprintf('FAIL [4] name_eq_value_lowering: val=%g cls=%s\n', val, key_cls);
    end
catch e
    fprintf('FAIL [4] name_eq_value_lowering: %s\n', e.message);
end

% 5. str2func on an anonymous function string creates a multi-arg callable handle
total = total + 1;
try
    fh = str2func('@(x, y) x .* y + 1');
    y = fh([2, 3], [4, 5]);
    if isequal(y, [9, 16])
        fprintf('PASS [5] str2func_anonymous_handle\n'); passed = passed + 1;
    else
        fprintf('FAIL [5] str2func_anonymous_handle: mismatch\n');
    end
catch e
    fprintf('FAIL [5] str2func_anonymous_handle: %s\n', e.message);
end

% 6. Strict error parity: `if NaN` and non-scalar `[true, false] && true` must throw
total = total + 1;
try
    err_nan = false;
    try
        helper_if_cond(NaN);
    catch
        err_nan = true;
    end
    err_vec_sc = false;
    try
        helper_shortcircuit([true, false], true);
    catch
        err_vec_sc = true;
    end
    if err_nan && err_vec_sc
        fprintf('PASS [6] strict_if_nan_and_shortcircuit\n'); passed = passed + 1;
    else
        fprintf('FAIL [6] strict_if_nan_and_shortcircuit: err_nan=%d err_vec_sc=%d\n', err_nan, err_vec_sc);
    end
catch e
    fprintf('FAIL [6] strict_if_nan_and_shortcircuit: %s\n', e.message);
end

fprintf('__REPRO_SCORE__ 03b_vm_scoping_raii_args %d/%d\n', passed, total);

function n = helper_persistent_tick()
    persistent cnt
    if isempty(cnt)
        cnt = 0;
    end
    cnt = cnt + 1;
    n = cnt;
end

function helper_global_add(d)
    global G_REPRO_ACC;
    G_REPRO_ACC = G_REPRO_ACC + d;
end

function helper_raii_step(box, should_throw)
    g1 = onCleanup(@() box.inc(10)); %#ok<NASGU>
    g2 = onCleanup(@() box.inc(100)); %#ok<NASGU>
    if should_throw
        error('Repro:Boom', 'boom');
    end
    box.inc(1);
end

function [val, key_cls] = helper_nv_probe(x, varargin)
    key_cls = class(varargin{1});
    val = x * varargin{2};
end

function y = helper_if_cond(c)
    if c
        y = 1;
    else
        y = 0;
    end
end

function r = helper_shortcircuit(a, b)
    if a && b
        r = 1;
    else
        r = 0;
    end
end
