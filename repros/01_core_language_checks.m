% 01_core_language_checks.m — Standalone Core MATLAB R2025b language & builtin checks
% Every check uses only standard Core MATLAB (no toolboxes) and prints PASS/FAIL.
% Run with:
%   runmat run repros/01_core_language_checks.m

passed = 0;
total = 0;

% 1. Colon vs relational operator precedence: (1:4 == 2) -> [false, true, false, false]
total = total + 1;
try
    r = (1:4 == 2);
    if isequal(r, [false, true, false, false])
        fprintf('PASS [1] colon_rel_precedence\n'); passed = passed + 1;
    else
        fprintf('FAIL [1] colon_rel_precedence: unexpected value\n');
    end
catch e
    fprintf('FAIL [1] colon_rel_precedence: %s\n', e.message);
end

% 2. Struct array construction from cell matrix values
total = total + 1;
try
    S = struct('a', {10, 20; 30, 40}, 'b', 99);
    if isequal(size(S), [2, 2]) && S(2, 1).a == 30 && S(2, 1).b == 99
        fprintf('PASS [2] struct_array_cell_ctor\n'); passed = passed + 1;
    else
        fprintf('FAIL [2] struct_array_cell_ctor: unexpected value\n');
    end
catch e
    fprintf('FAIL [2] struct_array_cell_ctor: %s\n', e.message);
end

% 3. Colon operator with NaN bound yields scalar NaN (MATLAB R2025b)
total = total + 1;
try
    r = 1:NaN;
    if isequal(size(r), [1, 1]) && isnan(r)
        fprintf('PASS [3] colon_nan_scalar\n'); passed = passed + 1;
    else
        fprintf('FAIL [3] colon_nan_scalar: size=[%d %d]\n', size(r, 1), size(r, 2));
    end
catch e
    fprintf('FAIL [3] colon_nan_scalar: %s\n', e.message);
end

% 4. Logical array auto-growth preserves logical type & zero-fills
total = total + 1;
try
    lg = [true, false];
    lg(5) = true;
    if islogical(lg) && isequal(lg, [true, false, false, false, true])
        fprintf('PASS [4] logical_autogrowth\n'); passed = passed + 1;
    else
        fprintf('FAIL [4] logical_autogrowth: mismatch\n');
    end
catch e
    fprintf('FAIL [4] logical_autogrowth: %s\n', e.message);
end

% 5. Exact imaginary cancellation narrows result to real (isreal == true)
total = total + 1;
try
    z = (1.0 + 2.0i) - 2.0i;
    if isreal(z) && z == 1.0
        fprintf('PASS [5] complex_cancel_isreal\n'); passed = passed + 1;
    else
        fprintf('FAIL [5] complex_cancel_isreal: isreal=%d\n', isreal(z));
    end
catch e
    fprintf('FAIL [5] complex_cancel_isreal: %s\n', e.message);
end

% 6. find() on a row vector returns a row vector [1, 3]
total = total + 1;
try
    idx = find([10, 0, 20, 0, 30]);
    if isequal(size(idx), [1, 3]) && isequal(idx, [1, 3, 5])
        fprintf('PASS [6] find_row_shape\n'); passed = passed + 1;
    else
        fprintf('FAIL [6] find_row_shape: size=[%d %d]\n', size(idx, 1), size(idx, 2));
    end
catch e
    fprintf('FAIL [6] find_row_shape: %s\n', e.message);
end

% 7. Cyclic sprintf formatting across remaining elements
total = total + 1;
try
    s = sprintf('(%d,%d)', [1, 2, 3]);
    if strcmp(s, '(1,2)(3,')
        fprintf('PASS [7] sprintf_cyclic\n'); passed = passed + 1;
    else
        fprintf('FAIL [7] sprintf_cyclic: got "%s"\n', s);
    end
catch e
    fprintf('FAIL [7] sprintf_cyclic: %s\n', e.message);
end

% 8. Multi-output LHS dependent subscript evaluation order
total = total + 1;
try
    k = 1;
    arr = [0, 0, 0, 0];
    [k, arr(k)] = helper_two_outs(3, 77);
    if k == 3 && isequal(arr, [0, 0, 77, 0])
        fprintf('PASS [8] multi_assign_lhs_order\n'); passed = passed + 1;
    else
        fprintf('FAIL [8] multi_assign_lhs_order: k=%g arr=[%g %g %g %g]\n', ...
            k, arr(1), arr(2), arr(3), arr(4));
    end
catch e
    fprintf('FAIL [8] multi_assign_lhs_order: %s\n', e.message);
end

% 9. Core linear algebra: expm, orth, vander
total = total + 1;
try
    A = [0, 1; -1, 0];
    E = expm(A);
    Q = orth([1, 2; 2, 4; 3, 6]);
    V = vander([1, 2, 3]);
    okE = max(max(abs(E - [cos(1), sin(1); -sin(1), cos(1)]))) < 1e-12;
    okQ = isequal(size(Q), [3, 1]) && abs(norm(Q) - 1.0) < 1e-12;
    okV = isequal(V, [1, 1, 1; 4, 2, 1; 9, 3, 1]);
    if okE && okQ && okV
        fprintf('PASS [9] core_linalg_expm_orth_vander\n'); passed = passed + 1;
    else
        fprintf('FAIL [9] core_linalg_expm_orth_vander: mismatch\n');
    end
catch e
    fprintf('FAIL [9] core_linalg_expm_orth_vander: %s\n', e.message);
end

% 10. Right matrix division with transposed operands: bt' / Ts'
total = total + 1;
try
    Ts = [2, 1, 0; 0, 3, 1; 0, 0, 4];
    bt = [1; 2; 3];
    yt = bt' / Ts';
    if max(abs(yt * Ts' - bt')) < 1e-12
        fprintf('PASS [10] mrdivide_transposed\n'); passed = passed + 1;
    else
        fprintf('FAIL [10] mrdivide_transposed: residual too high\n');
    end
catch e
    fprintf('FAIL [10] mrdivide_transposed: %s\n', e.message);
end

fprintf('__REPRO_SCORE__ 01_core_language_checks %d/%d\n', passed, total);

function [a, b] = helper_two_outs(x, y)
    a = x;
    b = y;
end
