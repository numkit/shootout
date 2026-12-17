classdef CounterBox < handle
% CounterBox — Minimal standard MATLAB handle class for OOP parity repros.
    properties (Constant)
        VERSION = 2
    end
    properties
        Value = 0
    end
    methods
        function obj = CounterBox(v)
            if nargin >= 1
                obj.Value = v;
            end
        end
        function inc(obj, d)
            obj.Value = obj.Value + d;
        end
    end
    methods (Static)
        function y = identity(x)
            if nargin == 0
                y = eye(2);
            else
                y = x;
            end
        end
    end
end
