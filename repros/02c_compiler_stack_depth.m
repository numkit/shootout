% 02c_compiler_stack_depth.m — Bytecode operand-stack verifier failure on RunMat
% Deep struct -> cell -> struct-array -> dynamic field indexing + CoW snapshot + try/catch.
% Expected MATLAB R2025b result: passes cleanly (`root.layers{2}.nodes(2).w == [4, -99; 6, 7]`).
%
% Run with:
%   runmat --config repros/runmat_cpu.toml run repros/02c_compiler_stack_depth.m

n1 = struct('w', [1, 2, 3], 'tag', 'a');
n2 = struct('w', [4, 5; 6, 7], 'tag', 'b');
root.layers = {struct('nodes', n1), struct('nodes', [n1, n2])};

snap = root;
wfield = 'w';
deep_read = root.layers{2}.nodes(2).(wfield)(2, end);

root.layers{2}.nodes(2).(wfield)(1, 2) = -99;
root.layers{2}.nodes(1).(strcat('t', 'ag')) = 'updated';

caught_bad_field = false;
s = struct();
try
    s.('123invalid') = 1;
catch
    caught_bad_field = true;
end

ok = (deep_read == 7) ...
    && isequal(root.layers{2}.nodes(2).w, [4, -99; 6, 7]) ...
    && strcmp(root.layers{2}.nodes(1).tag, 'updated') ...
    && isequal(snap.layers{2}.nodes(2).w, [4, 5; 6, 7]) ...
    && caught_bad_field;

fprintf('deep_dyn_chain_cow: ok=%d\n', ok);
fprintf('__REPRO_SCORE__ 02c_compiler_stack_depth %d/1\n', ok);
