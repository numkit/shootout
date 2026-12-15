function chk = k02_mandelbrot()
% k02_mandelbrot — Branch-heavy escape-time fractal loop (160x160, max_it = 128)
    w = 160;
    h = 160;
    max_it = 128;
    total = 0.0;
    for py = 1:h
        y0 = -1.2 + 2.4 * double(py - 1) / double(h - 1);
        for px = 1:w
            x0 = -2.0 + 2.8 * double(px - 1) / double(w - 1);
            x = 0.0;
            y = 0.0;
            it = 0;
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
