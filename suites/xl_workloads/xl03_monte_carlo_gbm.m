% xl03_monte_carlo_gbm.m — Deterministic LCG Black-Scholes Monte-Carlo GBM
% Mirrors RunMat's monte-carlo-analysis/runmat_lcg.m without env/exist dependencies.

run_mc('M250k_T64', 250000, 64);
run_mc('M1M_T64', 1000000, 64);

function run_mc(tier, M, T)
    % Warmup
    chk = mc_gbm_lcg(10000, 8);
    if isnan(chk), error('xl03 warmup NaN'); end

    trials = zeros(1, 3);
    sink = 0.0;
    for tr = 1:3
        t0 = tic;
        r = mc_gbm_lcg(M, T);
        trials(tr) = toc(t0) * 1000.0;
        sink = sink + r;
        if tr == 1, chk = r; end
    end
    if isnan(sink), chk = NaN; end
    s_tr = sort(trials);
    med_ms = s_tr(2);
    min_ms = s_tr(1);
    spread = ((s_tr(3) - s_tr(1)) / max(med_ms, 1e-9)) * 100.0;
    fprintf('__SHOOTOUT_XL__ monte_carlo_gbm %s M=%d,T=%d %.6f %.6f %.2f %.12g\n', ...
        tier, M, T, med_ms, min_ms, spread, chk);
end

function price = mc_gbm_lcg(M, T)
    S0 = single(100.0);
    mu = single(0.05);
    sigma = single(0.20);
    dt = single(1.0 / 252.0);
    K = single(100.0);

    S = ones(M, 1, 'single') * S0;
    sqrt_dt = sqrt(dt);
    drift = (mu - single(0.5) * sigma^2) * dt;
    scale = sigma * sqrt_dt;

    rid = reshape(0:(M - 1), [M, 1]);
    twoM = double(M) * 2.0;
    for t = 1:T
        salt = double(t - 1) * twoM;
        idx1 = double(rid) + salt;
        idx2 = double(rid) + salt + double(M);
        state1 = mod(1664525.0 .* idx1 + 1013904223.0, 4294967296.0);
        state2 = mod(1664525.0 .* idx2 + 1013904223.0, 4294967296.0);
        u1 = max(state1 ./ 4294967296.0, 1.0 / 4294967296.0);
        u2 = state2 ./ 4294967296.0;
        r = sqrt(-2.0 .* log(u1));
        theta = 2.0 * pi .* u2;
        z = single(r .* cos(theta));
        S = S .* exp(drift + scale .* z);
    end

    payoff = max(S - K, single(0.0));
    price = double(mean(payoff, 'all') * exp(-mu * single(T) * dt));
end
