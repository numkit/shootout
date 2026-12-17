% 07b_xl_pure_f32_gpu_mlp_stencil.m — Pure single-precision (f32) 8-layer batched MLP inference
% Zero double arrays inside compute loops; proves wgpu GPU activation on RunMat
% (~3.6 s / 8.98 s GPU vs ~5.05 s / 9.84 s CPU in xl09) while comparing against NumKit / MATLAB CPU.
% Expected MATLAB R2025b checksums:
%   mlp_f32_1024x512 : chk = 2.99926257 (~17 ms in MATLAB)
%   mlp_f32_2048x512 : chk = 3.52967501 (~27 ms in MATLAB)
%
% Run CPU / GPU:
%   runmat --config repros/runmat_cpu.toml run repros/07b_xl_pure_f32_gpu_mlp_stencil.m
%   runmat --config repros/runmat_gpu.toml run repros/07b_xl_pure_f32_gpu_mlp_stencil.m

[ms1, chk1] = bench_mlp_f32(1024, 512);
ok1 = abs(chk1 - 2.9992625) < 1e-3;
fprintf('mlp_f32_1024x512 : %8.3f ms  chk=%.12g  match=%d\n', ms1, chk1, ok1);

[ms2, chk2] = bench_mlp_f32(2048, 512);
ok2 = abs(chk2 - 3.529675) < 1e-3;
fprintf('mlp_f32_2048x512 : %8.3f ms  chk=%.12g  match=%d\n', ms2, chk2, ok2);

fprintf('__REPRO_SCORE__ 07b_xl_pure_f32_gpu_mlp_stencil %d/2\n', ok1 + ok2);

function [ms, chk] = bench_mlp_f32(B, D)
    rb = reshape(single(1:B), [B, 1]) * single(0.003);
    cd = reshape(single(1:D), [1, D]) * single(0.007);
    X = sin(rb + cd);
    rd = reshape(single(1:D), [D, 1]) * single(0.011);
    W1 = cos(rd + cd) * single(0.05);
    W2 = sin(rd - cd) * single(0.05);
    b1 = sin(cd) * single(0.01);
    b2 = cos(cd) * single(0.01);

    Hw = run_mlp_layers(X(1:min(64, B), :), W1, b1, W2, b2);
    if isnan(double(mean(Hw, 'all'))), error('warmup NaN'); end

    t0 = tic;
    H = run_mlp_layers(X, W1, b1, W2, b2);
    chk = double(mean(H, 'all'));
    ms = toc(t0) * 1000.0;
end

function H = run_mlp_layers(H, W1, b1, W2, b2)
    z = single(0.0);
    for l = 1:4
        H = tanh(H * W1 + b1);
        H = max(H * W2 + b2, z);
    end
end
