% 06_xl_ewise_and_linalg.m — Ordinary MATLAB array fusion, GEMM, LU & 2D FFT (no gpuArray)
% Expected MATLAB R2025b checksums:
%   ewise_f32_20M : chk = 0.14338105917     (~60 ms in MATLAB)
%   gemm_f64_1024 : chk = 0.0467016058887   (~11.5 ms in MATLAB)
%   lu_f64_1024   : chk = 513.14596591      (~25 ms in MATLAB)
%   fft2_2048     : chk = 376.673213478     (~22 ms in MATLAB)
%
% Run CPU / GPU:
%   runmat --config repros/runmat_cpu.toml run repros/06_xl_ewise_and_linalg.m
%   runmat --config repros/runmat_gpu.toml run repros/06_xl_ewise_and_linalg.m

% 1) 20M single-precision elementwise chain + reduction
x = single(linspace(0, 4 * pi, 20000000));
w0 = ewise_f32(x(1:65536)); %#ok<NASGU>
t0 = tic; chk1 = ewise_f32(x); ms1 = toc(t0) * 1000.0;
ok1 = abs(chk1 - 0.14338105917) < 1e-4;
fprintf('ewise_f32_20M : %8.3f ms  chk=%.12g  match=%d\n', ms1, chk1, ok1);

% 2) 1024x1024 f64 GEMM
n = 1024;
r = (1:n)' * 0.13; c = (1:n) * (0.13 * 1.7);
A = sin(r + c) + 0.25 * cos(r - c);
r2 = (1:n)' * 0.29; c2 = (1:n) * (0.29 * 1.7);
B = sin(r2 + c2) + 0.25 * cos(r2 - c2);
Aw = A(1:128, 1:128) * B(1:128, 1:128); %#ok<NASGU>
t0 = tic; C = A * B; ms2 = toc(t0) * 1000.0;
chk2 = C(1, 1) + C(end, end) + C(1, end);
ok2 = abs(chk2 - 0.0467016058887) < 1e-8;
fprintf('gemm_f64_1024 : %8.3f ms  chk=%.12g  match=%d\n', ms2, chk2, ok2);

% 3) 1024x1024 LU factorization
rm = (1:n)' * 0.017; cm = (1:n) * 0.031;
D = sin(rm + cm) + 0.1 * cos(rm - 2.0 * cm) + (double(n) * 0.5) * eye(n);
[~, ~, ~] = lu(D(1:64, 1:64), 'vector');
t0 = tic; [L, U, p] = lu(D, 'vector'); ms3 = toc(t0) * 1000.0;
chk3 = U(1, 1) + L(end, 1) + double(p(1));
ok3 = abs(chk3 - 513.14596591) < 1e-8;
fprintf('lu_f64_1024   : %8.3f ms  chk=%.12g  match=%d\n', ms3, chk3, ok3);

% 4) 2048x2048 2D FFT
nf = 2048;
rf = (1:nf)' * 0.019; cf = (1:nf) * 0.027;
X = sin(rf + cf) + 0.5 * cos(rf - cf);
fw = fft2(X(1:64, 1:64)); %#ok<NASGU>
t0 = tic; F = fft2(X); ms4 = toc(t0) * 1000.0;
chk4 = abs(F(2, 2)) + real(F(1, 1));
ok4 = abs(chk4 - 376.673213478) < 1e-5;
fprintf('fft2_2048     : %8.3f ms  chk=%.12g  match=%d\n', ms4, chk4, ok4);

fprintf('__REPRO_SCORE__ 06_xl_ewise_and_linalg %d/4\n', ok1 + ok2 + ok3 + ok4);

function m = ewise_f32(x)
    y0 = sin(x) .* exp(-x / single(10));
    y1 = y0 .* cos(x / single(4)) + single(0.25) .* (y0 .^ 2);
    y2 = tanh(y1) + single(0.1) .* y1;
    m = double(mean(y2, 'all'));
end
