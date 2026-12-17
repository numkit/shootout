% 07c_xl_4k_image_f32.m — Pure single-precision (f32) 4K image batch normalization + gamma + MSE
% Mirrors RunMat's 4k-image-processing benchmark (2x2160x3840 f32 tensor, zero double inside kernel).
% Expected MATLAB R2025b checksum:
%   chk = 0.165092810988
%
% Run CPU / GPU:
%   runmat --config repros/runmat_cpu.toml run repros/07c_xl_4k_image_f32.m
%   runmat --config repros/runmat_gpu.toml run repros/07c_xl_4k_image_f32.m

imgs_w = build_f32_frames(2, 128, 128);
w0 = norm_gamma_mse(imgs_w); %#ok<NASGU>

imgs = build_f32_frames(2, 2160, 3840);
t0 = tic;
chk = norm_gamma_mse(imgs);
ms = toc(t0) * 1000.0;
ok = abs(chk - 0.165092810988) < 1e-4;

fprintf('image_4k_f32_B2 : %8.3f ms  chk=%.12g  match=%d\n', ms, chk, ok);
fprintf('__REPRO_SCORE__ 07c_xl_4k_image_f32 %d/1\n', ok);

function imgs = build_f32_frames(B, H, W)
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
