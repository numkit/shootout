% xl05_gemm_dense.m — Large dense GEMM (1024x1024 and 2048x2048) in double & single

run_gemm('gemm_f64', 'N1024', 1024, false);
run_gemm('gemm_f64', 'N2048', 2048, false);
run_gemm('gemm_f32', 'N1024', 1024, true);
run_gemm('gemm_f32', 'N2048', 2048, true);

function run_gemm(op_name, tier, n, is_f32)
    A = make_mat(n, is_f32, 0.13);
    B = make_mat(n, is_f32, 0.29);
    % Warmup
    Aw = make_mat(128, is_f32, 0.13);
    Cw = Aw * Aw;
    if isnan(Cw(1, 1)), error('xl05 warmup NaN'); end

    nt = 5;
    if n >= 2048
        nt = 3;
    end
    trials = zeros(1, nt);
    chk = 0.0;
    sink = 0.0;
    for tr = 1:nt
        t0 = tic;
        C = A * B;
        trials(tr) = toc(t0) * 1000.0;
        r = double(C(1, 1)) + double(C(end, end)) + double(C(1, end));
        if tr == 1, chk = r; end
        sink = sink + r;
    end
    if isnan(sink), chk = NaN; end
    s_tr = sort(trials);
    med_ms = s_tr(ceil(nt / 2));
    min_ms = s_tr(1);
    spread = ((s_tr(nt) - s_tr(1)) / max(med_ms, 1e-9)) * 100.0;
    fprintf('__SHOOTOUT_XL__ %s %s %dx%d %.6f %.6f %.2f %.12g\n', ...
        op_name, tier, n, n, med_ms, min_ms, spread, chk);
end

function M = make_mat(n, is_f32, phase)
    r = (1:n)' * phase;
    c = (1:n) * (phase * 1.7);
    M = sin(r + c) + 0.25 * cos(r - c);
    if is_f32
        M = single(M);
    end
end
