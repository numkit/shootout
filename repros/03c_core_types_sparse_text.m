% 03c_core_types_sparse_text.m — Complex branch cuts, sparse, chol, table, regexp, histcounts, file I/O
% Self-contained Core MATLAB checks covering key type & stdlib divergences.
%
% Run with:
%   runmat --config repros/runmat_cpu.toml run repros/03c_core_types_sparse_text.m

passed = 0;
total = 0;

% 1. Complex branch cuts on negative reals: log(-1), (-1)^0.5
total = total + 1;
try
    z1 = log(-1.0);
    z2 = (-1.0) ^ 0.5;
    ok1 = ~isreal(z1) && abs(real(z1)) < 1e-12 && abs(imag(z1) - pi) < 1e-12;
    ok2 = ~isreal(z2) && abs(real(z2)) < 1e-12 && abs(imag(z2) - 1.0) < 1e-12;
    if ok1 && ok2
        fprintf('PASS [1] complex_branch_cuts\n'); passed = passed + 1;
    else
        fprintf('FAIL [1] complex_branch_cuts: log(-1)=%.4g%+.4gi\n', real(z1), imag(z1));
    end
catch e
    fprintf('FAIL [1] complex_branch_cuts: %s\n', e.message);
end

% 2. Sparse matrix column sum + full + spdiags normalization (PageRank step)
total = total + 1;
try
    A = sparse([2, 3, 1, 3], [1, 2, 3, 1], [1, 1, 1, 1], 3, 3);
    A = spones(A);
    deg = full(sum(A, 1));
    P = A * spdiags((1.0 ./ deg)', 0, 3, 3);
    col_sums = full(sum(P, 1));
    if isequal(deg, [2, 1, 1]) && max(abs(col_sums - [1.0, 1.0, 1.0])) < 1e-12
        fprintf('PASS [2] sparse_sum_and_spmv\n'); passed = passed + 1;
    else
        fprintf('FAIL [2] sparse_sum_and_spmv: mismatch\n');
    end
catch e
    fprintf('FAIL [2] sparse_sum_and_spmv: %s\n', e.message);
end

% 3. Two-output [R, p] = chol(indefinite) returns p > 0 without throwing
total = total + 1;
try
    [R, p] = chol([1, 2; 2, 1]);
    if p == 2 && isequal(size(R), [1, 1]) && abs(R(1, 1) - 1.0) < 1e-12
        fprintf('PASS [3] chol_two_output_indefinite\n'); passed = passed + 1;
    else
        fprintf('FAIL [3] chol_two_output_indefinite: p=%g\n', p);
    end
catch e
    fprintf('FAIL [3] chol_two_output_indefinite: %s\n', e.message);
end

% 4. table construction, logical row filtering, and {} brace matrix extraction
total = total + 1;
try
    Id = [1; 2; 3];
    Val = [10.5; 25.0; 30.5];
    T = table(Id, Val);
    T_sub = T(T.Val > 20.0, :);
    M = T_sub{:, {'Id', 'Val'}};
    if isequal(M, [2, 25.0; 3, 30.5])
        fprintf('PASS [4] table_brace_and_row_filter\n'); passed = passed + 1;
    else
        fprintf('FAIL [4] table_brace_and_row_filter: mismatch\n');
    end
catch e
    fprintf('FAIL [4] table_brace_and_row_filter: %s\n', e.message);
end

% 5. regexp('tokens', 'once') on char vector returns cell of char (not string)
total = total + 1;
try
    tok = regexp('id=42 tag=ok', 'id=(\d+)\s+tag=([a-z]+)', 'tokens', 'once');
    if iscell(tok) && numel(tok) == 2 && ischar(tok{1}) && strcmp(tok{1}, '42') ...
            && ischar(tok{2}) && strcmp(tok{2}, 'ok')
        fprintf('PASS [5] regexp_tokens_char_class\n'); passed = passed + 1;
    else
        fprintf('FAIL [5] regexp_tokens_char_class: class=%s\n', class(tok{1}));
    end
catch e
    fprintf('FAIL [5] regexp_tokens_char_class: %s\n', e.message);
end

% 6. histcounts(..., 'Normalization', 'cdf')
total = total + 1;
try
    c = histcounts([1, 2, 2, 3, 4, 5, 5, 5, 6, 8, 9], [0, 3, 6, 10], 'Normalization', 'cdf');
    exp_cdf = [3/11, 8/11, 1.0];
    if max(abs(c - exp_cdf)) < 1e-12
        fprintf('PASS [6] histcounts_cdf_normalization\n'); passed = passed + 1;
    else
        fprintf('FAIL [6] histcounts_cdf_normalization: got [%.4f %.4f %.4f]\n', c(1), c(2), c(3));
    end
catch e
    fprintf('FAIL [6] histcounts_cdf_normalization: %s\n', e.message);
end

% 7. Binary I/O: fwrite + fseek + ftell + fread('int32')
total = total + 1;
try
    tmp = [tempname, '.bin'];
    fid = fopen(tmp, 'wb');
    fwrite(fid, int32([10, 20, 30, 40]), 'int32');
    fclose(fid);

    fid2 = fopen(tmp, 'rb');
    st = fseek(fid2, 8, 'bof');
    pos = ftell(fid2);
    val = fread(fid2, 1, 'int32');
    fclose(fid2);
    delete(tmp);

    if st == 0 && pos == 8 && double(val) == 30
        fprintf('PASS [7] binary_io_fseek_ftell\n'); passed = passed + 1;
    else
        fprintf('FAIL [7] binary_io_fseek_ftell: st=%g pos=%g val=%g\n', st, pos, double(val));
    end
catch e
    fprintf('FAIL [7] binary_io_fseek_ftell: %s\n', e.message);
end

fprintf('__REPRO_SCORE__ 03c_core_types_sparse_text %d/%d\n', passed, total);
