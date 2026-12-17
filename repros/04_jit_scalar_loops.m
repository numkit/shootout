% 04_jit_scalar_loops.m — Scalar & nested loop JIT kernels (Core MATLAB)
% Benchmarks scalar harmonic, Mandelbrot escape-time, and O(N^2) N-body symplectic.
% Expected MATLAB R2025b JIT checksums & reference times:
%   k01_harmonic : chk = 889.63264407   (~4.8 ms in MATLAB)
%   k02_mandel   : chk = 855418         (~2.7 ms in MATLAB)
%   k05_nbody    : chk = -26.0366861375 (~4.9 ms in MATLAB)
%
% Run with:
%   runmat run repros/04_jit_scalar_loops.m

% Warmup
w1 = kern_harmonic(); %#ok<NASGU>
w2 = kern_mandelbrot(); %#ok<NASGU>
w3 = kern_nbody(); %#ok<NASGU>

t0 = tic; chk1 = kern_harmonic();   ms1 = toc(t0) * 1000.0;
t0 = tic; chk2 = kern_mandelbrot(); ms2 = toc(t0) * 1000.0;
t0 = tic; chk3 = kern_nbody();      ms3 = toc(t0) * 1000.0;

ok1 = abs(chk1 - 889.63264407) < 1e-6;
ok2 = abs(chk2 - 855418.0) < 1e-6;
ok3 = abs(chk3 - (-26.0366861375)) < 1e-6;

fprintf('k01_harmonic : %8.3f ms  chk=%.12g  match=%d\n', ms1, chk1, ok1);
fprintf('k02_mandel   : %8.3f ms  chk=%.12g  match=%d\n', ms2, chk2, ok2);
fprintf('k05_nbody    : %8.3f ms  chk=%.12g  match=%d\n', ms3, chk3, ok3);
fprintf('__REPRO_SCORE__ 04_jit_scalar_loops %d/3\n', ok1 + ok2 + ok3);

function chk = kern_harmonic()
    acc = 0.0;
    x = 0.125;
    for k = 1:300000
        s = sin(x);
        c = cos(x);
        acc = acc + (s * s - c * c) * 0.5 + x * 1e-6;
        x = x + 0.000173;
        if x > 3.141592653589793
            x = x - 6.283185307179586;
        end
    end
    chk = acc;
end

function chk = kern_mandelbrot()
    w = 160; h = 160; max_it = 128;
    total = 0.0;
    for py = 1:h
        y0 = -1.2 + 2.4 * double(py - 1) / double(h - 1);
        for px = 1:w
            x0 = -2.0 + 2.8 * double(px - 1) / double(w - 1);
            x = 0.0; y = 0.0; it = 0;
            while (x * x + y * y <= 4.0) && (it < max_it)
                xt = x * x - y * y + x0;
                y = 2.0 * x * y + y0;
                x = xt;
                it = it + 1;
            end
            total = total + double(it);
        end
    end
    chk = total;
end

function chk = kern_nbody()
    n = 64; steps = 80;
    px = zeros(1, n); py = zeros(1, n); pz = zeros(1, n);
    vx = zeros(1, n); vy = zeros(1, n); vz = zeros(1, n);
    m  = zeros(1, n);
    for i = 1:n
        a = double(i) * 0.17;
        px(i) = cos(a) * (1.0 + 0.05 * double(i));
        py(i) = sin(a) * (1.0 + 0.05 * double(i));
        pz(i) = 0.1 * sin(2.0 * a);
        vx(i) = -0.2 * sin(a);
        vy(i) = 0.2 * cos(a);
        vz(i) = 0.01 * cos(3.0 * a);
        m(i)  = 0.01 / double(n);
    end
    dt = 0.01; soft = 1e-4;
    for s = 1:steps
        for i = 1:n
            ax = 0.0; ay = 0.0; az = 0.0;
            xi = px(i); yi = py(i); zi = pz(i);
            for j = 1:n
                dx = px(j) - xi; dy = py(j) - yi; dz = pz(j) - zi;
                r2 = dx * dx + dy * dy + dz * dz + soft;
                inv_r = 1.0 / sqrt(r2);
                inv_r3 = inv_r * inv_r * inv_r * m(j);
                ax = ax + dx * inv_r3;
                ay = ay + dy * inv_r3;
                az = az + dz * inv_r3;
            end
            vx(i) = vx(i) + dt * ax;
            vy(i) = vy(i) + dt * ay;
            vz(i) = vz(i) + dt * az;
        end
        for i = 1:n
            px(i) = px(i) + dt * vx(i);
            py(i) = py(i) + dt * vy(i);
            pz(i) = pz(i) + dt * vz(i);
        end
    end
    chk = 0.0;
    for i = 1:n
        chk = chk + px(i) + 0.5 * py(i) + 0.25 * pz(i);
    end
end
