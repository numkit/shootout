% 07_xl_wgpu_monte_carlo.m — Deterministic LCG Monte-Carlo GBM (M = 250,000, T = 64)
% Mirrors vectorized Black-Scholes Monte-Carlo in standard MATLAB (no gpuArray).
% Expected MATLAB R2025b checksum & time:
%   chk = 22.262046814 (~200 ms in MATLAB)
%
% Run CPU / GPU:
%   runmat --config repros/runmat_cpu.toml run repros/07_xl_wgpu_monte_carlo.m
%   runmat --config repros/runmat_gpu.toml run repros/07_xl_wgpu_monte_carlo.m

% Warmup
w0 = mc_gbm_lcg(10000, 8); %#ok<NASGU>

t0 = tic;
chk = mc_gbm_lcg(250000, 64);
ms = toc(t0) * 1000.0;
ok = abs(chk - 22.262046814) < 1e-4;

fprintf('mc_gbm_250k_64 : %8.3f ms  chk=%.12g  match=%d\n', ms, chk, ok);
fprintf('__REPRO_SCORE__ 07_xl_wgpu_monte_carlo %d/1\n', ok);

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
