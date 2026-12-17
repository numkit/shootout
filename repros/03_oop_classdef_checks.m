% 03_oop_classdef_checks.m — Standard MATLAB R2025b classdef & handle checks
% Uses CounterBox.m in the same folder.
%
% Run with:
%   runmat run repros/03_oop_classdef_checks.m

passed = 0;
total = 0;

b1 = CounterBox(10);
b2 = CounterBox(20);

% 1. Constant property via ClassName and via instance
total = total + 1;
try
    v = [CounterBox.VERSION, b1.VERSION];
    if isequal(v, [2, 2])
        fprintf('PASS [1] constant_property_access\n'); passed = passed + 1;
    else
        fprintf('FAIL [1] constant_property_access\n');
    end
catch e
    fprintf('FAIL [1] constant_property_access: %s\n', e.message);
end

% 2. Static method call on an instance
total = total + 1;
try
    I = b1.identity();
    if isequal(I, eye(2))
        fprintf('PASS [2] static_method_on_instance\n'); passed = passed + 1;
    else
        fprintf('FAIL [2] static_method_on_instance\n');
    end
catch e
    fprintf('FAIL [2] static_method_on_instance: %s\n', e.message);
end

% 3. Introspection: isa + isprop
total = total + 1;
try
    if isa(b1, 'CounterBox') && isprop(b1, 'Value') && ~isprop(b1, 'NoSuchProp')
        fprintf('PASS [3] isa_and_isprop\n'); passed = passed + 1;
    else
        fprintf('FAIL [3] isa_and_isprop\n');
    end
catch e
    fprintf('FAIL [3] isa_and_isprop: %s\n', e.message);
end

% 4. delete(b1) + isvalid([b1, b2]) on object array
total = total + 1;
try
    b1.inc(5);
    if b1.Value ~= 15, error('inc failed'); end
    delete(b1);
    vv = isvalid([b1, b2]);
    if isequal(vv, [false, true])
        fprintf('PASS [4] delete_and_isvalid_array\n'); passed = passed + 1;
    else
        fprintf('FAIL [4] delete_and_isvalid_array\n');
    end
catch e
    fprintf('FAIL [4] delete_and_isvalid_array: %s\n', e.message);
end

fprintf('__REPRO_SCORE__ 03_oop_classdef_checks %d/%d\n', passed, total);
