% xl09_mlp_forward_f32.m — Pure single-precision (f32) batched 8-layer MLP forward pass
% Zero double arrays inside compute loops; tests f32 GEMM + broadcasted bias + tanh/ReLU fusion.

run_mlp_f32('B1024_D512', 1024, 512);
run_mlp_f32('B2048_D512', 2048, 512);

function run_mlp_f32(tier, B, D)
    rb = reshape(single(1:B), [B, 1]) * single(0.003);
    cd = reshape(single(1:D), [1, D]) * single(0.007);
    X = sin(rb + cd);
    rd = reshape(single(1:D), [D, 1]) * single(0.011);
    W1 = cos(rd + cd) * single(0.05);
    W2 = sin(rd - cd) * single(0.05);
    b1 = sin(cd) * single(0.01);
    b2 = cos(cd) * single(0.01);

    % Warmup on small batch
    Hw = run_mlp_layers(X(1:min(64, B), :), W1, b1, W2, b2);
    if isnan(double(mean(Hw, 'all'))), error('xl09 warmup NaN'); end

    trials = zeros(1, 3);
    sink = 0.0;
    chk = 0.0;
    for tr = 1:3
        t0 = tic;
        H = run_mlp_layers(X, W1, b1, W2, b2);
        trials(tr) = toc(t0) * 1000.0;
        res = double(mean(H, 'all'));
        sink = sink + res;
        if tr == 1, chk = res; end
    end
    if isnan(sink), chk = NaN; end
    s_tr = sort(trials);
    med_ms = s_tr(2);
    min_ms = s_tr(1);
    spread = ((s_tr(3) - s_tr(1)) / max(med_ms, 1e-9)) * 100.0;
    shape_str = sprintf('%dx%d,L=8', B, D);
    fprintf('__SHOOTOUT_XL__ mlp_forward_f32 %s %s %.6f %.6f %.2f %.12g\n', ...
        tier, shape_str, med_ms, min_ms, spread, chk);
end

function H = run_mlp_layers(H, W1, b1, W2, b2)
    z = single(0.0);
    for l = 1:4
        H = tanh(H * W1 + b1);
        H = max(H * W2 + b2, z);
    end
end
