% 08_aot_compile_minimal.m — Minimal self-contained script for AOT compilation test
% Compile & run with:
%   runmat --config repros/runmat_cpu.toml compile repros/08_aot_compile_minimal.m -o aot_test
%
% Expected MATLAB R2025b output:
%   889.63264407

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
fprintf('%.12g\n', acc);
