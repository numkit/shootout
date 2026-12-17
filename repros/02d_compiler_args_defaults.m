% 02d_compiler_args_defaults.m — MATLAB R2025b `arguments` dependent defaults & size coercion
% Expected MATLAB R2025b result: passes (`r == [5, 10, 16]` and `v == [1, 2, 3]`).
% Triggers `RunMat:FunctionArgumentDefaultUnsupported` in RunMat v0.7.5 at compile time.
%
% Run with:
%   runmat --config repros/runmat_cpu.toml run repros/02d_compiler_args_defaults.m

r = helper_args_defaults(5);
v = helper_as_row([1; 2; 3]);
ok = isequal(r, [5, 10, 16]) && isequal(size(v), [1, 3]) && isequal(v, [1, 2, 3]);
fprintf('args_dependent_defaults: r=[%g %g %g] match=%d\n', r(1), r(2), r(3), ok);
fprintf('__REPRO_SCORE__ 02d_compiler_args_defaults %d/1\n', ok);

function vec = helper_args_defaults(a, b, c)
    arguments
        a (1,1) double = 3
        b (1,1) double = 2 * a
        c (1,1) double = a + b + 1
    end
    vec = [a, b, c];
end

function row_v = helper_as_row(col_v)
    arguments
        col_v (1,:) double
    end
    row_v = col_v;
end
