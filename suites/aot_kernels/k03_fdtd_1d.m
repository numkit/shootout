function chk = k03_fdtd_1d()
% k03_fdtd_1d — 1D Maxwell FDTD wave cavity (N = 1,600 cells, T = 800 steps)
    n = 1600;
    steps = 800;
    ez = zeros(1, n);
    hy = zeros(1, n - 1);
    ce = 0.5;
    ch = 0.5;
    src_pos = 800;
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
