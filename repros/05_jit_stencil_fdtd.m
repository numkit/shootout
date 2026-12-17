% 05_jit_stencil_fdtd.m — 1D FDTD stencil loop (N = 1,600 cells, T = 800 steps)
% Expected MATLAB R2025b JIT checksum & reference time:
%   chk = 12.6130706921 (~5.2 ms in MATLAB)
%
% Run with:
%   runmat run repros/05_jit_stencil_fdtd.m

% Warmup
w0 = kern_fdtd(100, 10); %#ok<NASGU>

t0 = tic;
chk = kern_fdtd(1600, 800);
ms = toc(t0) * 1000.0;
ok = abs(chk - 12.6130706921) < 1e-8;

fprintf('k03_fdtd_1d : %8.3f ms  chk=%.12g  match=%d\n', ms, chk, ok);
fprintf('__REPRO_SCORE__ 05_jit_stencil_fdtd %d/1\n', ok);

function chk = kern_fdtd(n, steps)
    ez = zeros(1, n);
    hy = zeros(1, n - 1);
    ce = 0.5;
    ch = 0.5;
    src_pos = floor(n / 2);
    for t = 1:steps
        for i = 1:(n - 1)
            hy(i) = hy(i) + ch * (ez(i + 1) - ez(i));
        end
        for i = 2:(n - 1)
            ez(i) = ez(i) + ce * (hy(i) - hy(i - 1));
        end
        dt = double(t) - 30.0;
        ez(src_pos) = ez(src_pos) + exp(-(dt * dt) / 100.0);
    end
    energy = 0.0;
    for i = 1:n
        energy = energy + ez(i) * ez(i);
    end
    chk = energy;
end
