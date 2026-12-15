function chk = k06_rk4_lorenz_ensemble()
% k06_rk4_lorenz_ensemble — Custom RK4 integrator stepping Lorenz system (15,000 steps)
    steps = 15000;
    x = 1.0;
    y = 1.0;
    z = 1.0;
    dt = 0.005;
    acc = 0.0;
    beta = 8.0 / 3.0;
    for s = 1:steps
        k1x = 10.0 * (y - x);
        k1y = x * (28.0 - z) - y;
        k1z = x * y - beta * z;

        x2 = x + 0.5 * dt * k1x;
        y2 = y + 0.5 * dt * k1y;
        z2 = z + 0.5 * dt * k1z;
        k2x = 10.0 * (y2 - x2);
        k2y = x2 * (28.0 - z2) - y2;
        k2z = x2 * y2 - beta * z2;

        x3 = x + 0.5 * dt * k2x;
        y3 = y + 0.5 * dt * k2y;
        z3 = z + 0.5 * dt * k2z;
        k3x = 10.0 * (y3 - x3);
        k3y = x3 * (28.0 - z3) - y3;
        k3z = x3 * y3 - beta * z3;

        x4 = x + dt * k3x;
        y4 = y + dt * k3y;
        z4 = z + dt * k3z;
        k4x = 10.0 * (y4 - x4);
        k4y = x4 * (28.0 - z4) - y4;
        k4z = x4 * y4 - beta * z4;

        x = x + (dt / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x);
        y = y + (dt / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y);
        z = z + (dt / 6.0) * (k1z + 2.0 * k2z + 2.0 * k3z + k4z);
        acc = acc + 1e-5 * (x + y + z);
    end
    chk = acc;
end
