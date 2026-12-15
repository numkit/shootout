% xl04_image_4k_pipeline.m — Batch 4K image normalization + gamma + MSE reduction
% Mirrors RunMat's 4k-image-processing benchmark (ordinary MATLAB arrays, single precision).

run_4k('B4', 4, 2160, 3840);
run_4k('B8', 8, 2160, 3840);

function run_4k(tier, B, H, W)
    imgs_small = build_lcg_frames(2, 256, 256);
    chk = norm_gamma_mse(imgs_small);
    if isnan(chk), error('xl04 warmup NaN'); end

    imgs = build_lcg_frames(B, H, W);
    trials = zeros(1, 3);
    sink = 0.0;
    for tr = 1:3
        t0 = tic;
        r = norm_gamma_mse(imgs);
        trials(tr) = toc(t0) * 1000.0;
        sink = sink + r;
        if tr == 1, chk = r; end
    end
    if isnan(sink), chk = NaN; end
    s_tr = sort(trials);
    med_ms = s_tr(2);
    min_ms = s_tr(1);
    spread = ((s_tr(3) - s_tr(1)) / max(med_ms, 1e-9)) * 100.0;
    fprintf('__SHOOTOUT_XL__ image_4k_pipeline %s %dx%dx%d %.6f %.6f %.2f %.12g\n', ...
        tier, B, H, W, med_ms, min_ms, spread, chk);
end

function imgs = build_lcg_frames(B, H, W)
    b_idx = reshape(single(0:(B - 1)), [B, 1, 1]);
    y_idx = reshape(single(0:(H - 1)), [1, H, 1]);
    x_idx = reshape(single(0:(W - 1)), [1, 1, W]);
    imgs = single(0.5) + single(0.5) .* sin(b_idx .* single(0.73) + y_idx .* single(0.013) + x_idx .* single(0.019));
end

function mse = norm_gamma_mse(imgs)
    gain = single(1.0123);
    bias = single(-0.02);
    gamma = single(1.8);
    eps0 = single(1e-6);

    mu = single(mean(imgs, [2, 3], 'native'));
    sigma = single(sqrt(mean((imgs - mu) .^ 2, [2, 3], 'native') + eps0));
    out = single(((imgs - mu) ./ sigma) * gain + bias);
    out = max(out, single(0.0));
    out = single(out .^ gamma);
    err = out - imgs;
    mse = double(mean(err .* err, 'all'));
end
