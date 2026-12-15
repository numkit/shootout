function chk = k05_nbody_symplectic()
% k05_nbody_symplectic — Direct O(N^2) N-body symplectic leapfrog (N = 64, 80 steps)
    n = 64;
    steps = 80;
    px = zeros(1, n);
    py = zeros(1, n);
    pz = zeros(1, n);
    vx = zeros(1, n);
    vy = zeros(1, n);
    vz = zeros(1, n);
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
    dt = 0.01;
    soft = 1e-4;
    for s = 1:steps
        for i = 1:n
            ax = 0.0;
            ay = 0.0;
            az = 0.0;
            xi = px(i);
            yi = py(i);
            zi = pz(i);
            for j = 1:n
                dx = px(j) - xi;
                dy = py(j) - yi;
                dz = pz(j) - zi;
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
