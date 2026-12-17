% 02_syntax_and_compiler_bugs.m — Core MATLAB parser & indexing cases
% Note: `[varargout{1:nargout}] = inner(varargin{:})` triggers a compile-time error in RunMat,
% so it lives in its own isolated script `02b_compiler_varargout.m` to avoid blocking these checks.
%
% Run with:
%   runmat run repros/02_syntax_and_compiler_bugs.m

passed = 0;
total = 0;

% 1. Contextual keywords ('arguments', 'properties', 'events') used as variable names
total = total + 1;
try
    res = eval('arguments = 10; properties = [3, 5]; events = 2; arguments + properties(end) - events');
    if res == 13
        fprintf('PASS [1] contextual_keywords_as_vars\n'); passed = passed + 1;
    else
        fprintf('FAIL [1] contextual_keywords_as_vars: got %g\n', res);
    end
catch e
    fprintf('FAIL [1] contextual_keywords_as_vars: %s\n', e.message);
end

% 2. Double ctranspose R'' == (R')'
total = total + 1;
try
    R = [1, 2; 3, 4]; %#ok<NASGU>
    R2 = eval('R''''');
    if isequal(R2, [1, 2; 3, 4])
        fprintf('PASS [2] double_ctranspose\n'); passed = passed + 1;
    else
        fprintf('FAIL [2] double_ctranspose: mismatch\n');
    end
catch e
    fprintf('FAIL [2] double_ctranspose: %s\n', e.message);
end

% 3. Dynamic field + cell brace + end chained indexing
total = total + 1;
try
    s = struct();
    s.f1 = {'head', [100, 200, 300], 'tail'};
    s.(strcat('f', '1')){2}(end - 1:end) = [222, 333];
    if isequal(s.f1{2}, [100, 222, 333])
        fprintf('PASS [3] dynamic_field_chained_end\n'); passed = passed + 1;
    else
        fprintf('FAIL [3] dynamic_field_chained_end: mismatch\n');
    end
catch e
    fprintf('FAIL [3] dynamic_field_chained_end: %s\n', e.message);
end

fprintf('__REPRO_SCORE__ 02_syntax_and_compiler_bugs %d/%d\n', passed, total);
