function chk = k01_scalar_harmonic()
% k01_scalar_harmonic — Tight scalar trig/polynomial recurrence loop (N = 300,000)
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
