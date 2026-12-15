% xl07_fft_and_sparse.m — Large 1D/2D FFT and 2D Poisson sparse direct solve

run_fft1d('N1M', 1048576);
run_fft2d('N2048', 2048);
run_sparse_poisson('G150', 150);
run_sparse_poisson('G300', 300);

function run_fft1d(tier, n)
    x = sin((0:(n - 1)) * 0.05) + 0.5i * cos((0:(n - 1)) * 0.03);
    fw = fft(x(1:1024));
    if isnan(real(fw(1))), error('fft1d warmup NaN'); end
    trials = zeros(1, 5);
    chk = 0.0;
    for tr = 1:5
        t0 = tic;
        f = fft(x);
        trials(tr) = toc(t0) * 1000.0;
        if tr == 1, chk = abs(f(2)) + real(f(1)) + abs(f(end)); end
    end
    s_tr = sort(trials);
    fprintf('__SHOOTOUT_XL__ fft_1d_xl %s N=%d %.6f %.6f %.2f %.12g\n', ...
        tier, n, s_tr(3), s_tr(1), ((s_tr(5) - s_tr(1)) / max(s_tr(3), 1e-9)) * 100.0, chk);
end

function run_fft2d(tier, n)
    r = (1:n)' * 0.019;
    c = (1:n) * 0.027;
    X = sin(r + c) + 0.5 * cos(r - c);
    fw = fft2(X(1:64, 1:64));
    if isnan(real(fw(1, 1))), error('fft2d warmup NaN'); end
    trials = zeros(1, 3);
    chk = 0.0;
    for tr = 1:3
        t0 = tic;
        F = fft2(X);
        trials(tr) = toc(t0) * 1000.0;
        if tr == 1, chk = abs(F(2, 2)) + real(F(1, 1)); end
    end
    s_tr = sort(trials);
    fprintf('__SHOOTOUT_XL__ fft_2d_xl %s %dx%d %.6f %.6f %.2f %.12g\n', ...
        tier, n, n, s_tr(2), s_tr(1), ((s_tr(3) - s_tr(1)) / max(s_tr(2), 1e-9)) * 100.0, chk);
end

function run_sparse_poisson(tier, g)
    n = g * g;
    % Assemble 2D 5-point Dirichlet Laplacian vectorially via sparse(I, J, V, n, n)
    p = (1:n)';
    rem_r = mod(p - 1, g) + 1;
    col_c = floor((p - 1) / g) + 1;
    p_up   = p(rem_r > 1);
    p_dn   = p(rem_r < g);
    p_left = p(col_c > 1);
    p_rght = p(col_c < g);
    ii = [p; p_up; p_dn; p_left; p_rght];
    jj = [p; p_up - 1; p_dn + 1; p_left - g; p_rght + g];
    vv = [4.0 * ones(n, 1); -ones(numel(p_up), 1); -ones(numel(p_dn), 1); -ones(numel(p_left), 1); -ones(numel(p_rght), 1)];
    L = sparse(ii, jj, vv, n, n);
    rhs = sin((1:n)' * 0.017);
    % Warmup
    xw = L(1:min(n, 256), 1:min(n, 256)) \ rhs(1:min(n, 256));
    if isnan(xw(1)), error('sparse warmup NaN'); end

    trials = zeros(1, 3);
    chk = 0.0;
    for tr = 1:3
        t0 = tic;
        x = L \ rhs;
        trials(tr) = toc(t0) * 1000.0;
        if tr == 1, chk = x(1) + x(end) + sum(x); end
    end
    s_tr = sort(trials);
    fprintf('__SHOOTOUT_XL__ sparse_poisson_solve %s %dx%d %.6f %.6f %.2f %.12g\n', ...
        tier, n, n, s_tr(2), s_tr(1), ((s_tr(3) - s_tr(1)) / max(s_tr(2), 1e-9)) * 100.0, chk);
end
