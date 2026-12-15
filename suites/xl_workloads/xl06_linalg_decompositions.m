% xl06_linalg_decompositions.m — Large dense linear solvers & factorizations

run_solve('N1024', 1024);
run_lu('N1024', 1024);
run_qr('N1024', 1024);
run_chol('N1024', 1024);
run_svd('N512', 512);

function A = make_dd_mat(n)
    r = (1:n)' * 0.017;
    c = (1:n) * 0.031;
    A = sin(r + c) + 0.1 * cos(r - 2.0 * c);
    A = A + (double(n) * 0.5) * eye(n);
end

function run_solve(tier, n)
    A = make_dd_mat(n);
    b = sin((1:n)' * 0.11);
    x0 = A(1:64, 1:64) \ b(1:64);
    if isnan(x0(1)), error('solve warmup NaN'); end
    trials = zeros(1, 3);
    chk = 0.0;
    for tr = 1:3
        t0 = tic;
        x = A \ b;
        trials(tr) = toc(t0) * 1000.0;
        if tr == 1, chk = x(1) + x(end) + sum(x); end
    end
    s_tr = sort(trials);
    fprintf('__SHOOTOUT_XL__ linalg_backslash %s %dx%d %.6f %.6f %.2f %.12g\n', ...
        tier, n, n, s_tr(2), s_tr(1), ((s_tr(3) - s_tr(1)) / max(s_tr(2), 1e-9)) * 100.0, chk);
end

function run_lu(tier, n)
    A = make_dd_mat(n);
    [~, ~, ~] = lu(A(1:64, 1:64), 'vector');
    trials = zeros(1, 3);
    chk = 0.0;
    for tr = 1:3
        t0 = tic;
        [L, U, p] = lu(A, 'vector');
        trials(tr) = toc(t0) * 1000.0;
        if tr == 1, chk = U(1, 1) + L(end, 1) + double(p(1)); end
    end
    s_tr = sort(trials);
    fprintf('__SHOOTOUT_XL__ linalg_lu %s %dx%d %.6f %.6f %.2f %.12g\n', ...
        tier, n, n, s_tr(2), s_tr(1), ((s_tr(3) - s_tr(1)) / max(s_tr(2), 1e-9)) * 100.0, chk);
end

function run_qr(tier, n)
    A = make_dd_mat(n);
    [~, ~] = qr(A(1:64, 1:64));
    trials = zeros(1, 3);
    chk = 0.0;
    for tr = 1:3
        t0 = tic;
        [~, R] = qr(A);
        trials(tr) = toc(t0) * 1000.0;
        if tr == 1, chk = abs(R(1, 1)) + abs(R(end, end)); end
    end
    s_tr = sort(trials);
    fprintf('__SHOOTOUT_XL__ linalg_qr %s %dx%d %.6f %.6f %.2f %.12g\n', ...
        tier, n, n, s_tr(2), s_tr(1), ((s_tr(3) - s_tr(1)) / max(s_tr(2), 1e-9)) * 100.0, chk);
end

function run_chol(tier, n)
    A = make_dd_mat(n);
    P = A' * A + eye(n);
    R0 = chol(P(1:64, 1:64));
    if isnan(R0(1, 1)), error('chol warmup NaN'); end
    trials = zeros(1, 3);
    chk = 0.0;
    for tr = 1:3
        t0 = tic;
        R = chol(P);
        trials(tr) = toc(t0) * 1000.0;
        if tr == 1, chk = R(1, 1) + R(end, end) + R(1, end); end
    end
    s_tr = sort(trials);
    fprintf('__SHOOTOUT_XL__ linalg_chol %s %dx%d %.6f %.6f %.2f %.12g\n', ...
        tier, n, n, s_tr(2), s_tr(1), ((s_tr(3) - s_tr(1)) / max(s_tr(2), 1e-9)) * 100.0, chk);
end

function run_svd(tier, n)
    A = make_dd_mat(n);
    [~, ~, ~] = svd(A(1:32, 1:32), 'econ');
    trials = zeros(1, 3);
    chk = 0.0;
    for tr = 1:3
        t0 = tic;
        sv = svd(A);
        trials(tr) = toc(t0) * 1000.0;
        if tr == 1, chk = sv(1) + sv(end) + sum(sv); end
    end
    s_tr = sort(trials);
    fprintf('__SHOOTOUT_XL__ linalg_svd %s %dx%d %.6f %.6f %.2f %.12g\n', ...
        tier, n, n, s_tr(2), s_tr(1), ((s_tr(3) - s_tr(1)) / max(s_tr(2), 1e-9)) * 100.0, chk);
end
