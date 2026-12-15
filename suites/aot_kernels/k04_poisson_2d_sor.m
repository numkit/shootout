function chk = k04_poisson_2d_sor()
% k04_poisson_2d_sor — 2D Gauss-Seidel / SOR stencil in column-major loops (96x96, 60 sweeps)
    n = 96;
    sweeps = 60;
    u = zeros(n, n);
    rhs = zeros(n, n);
    for j = 2:(n - 1)
        x = double(j - 1) / double(n - 1);
        for i = 2:(n - 1)
            y = double(i - 1) / double(n - 1);
            rhs(i, j) = sin(3.141592653589793 * x) * sin(3.141592653589793 * y);
        end
    end
    omega = 1.6;
    inv4 = 0.25;
    h2 = 1.0 / double((n - 1) * (n - 1));
    for s = 1:sweeps
        for j = 2:(n - 1)
            for i = 2:(n - 1)
                gs = inv4 * (u(i - 1, j) + u(i + 1, j) + u(i, j - 1) + u(i, j + 1) + h2 * rhs(i, j));
                u(i, j) = (1.0 - omega) * u(i, j) + omega * gs;
            end
        end
    end
    res = 0.0;
    for j = 1:n
        for i = 1:n
            res = res + u(i, j);
        end
    end
    chk = res;
end
