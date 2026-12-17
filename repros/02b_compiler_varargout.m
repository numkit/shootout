% 02b_compiler_varargout.m — Standard MATLAB `[varargout{1:nargout}] = fn(varargin{:})` forwarding
% Run with:
%   runmat run repros/02b_compiler_varargout.m

[s, c] = forward_wrapper(10, 20, 30);
ok = (s == 60 && c == 3);
fprintf('varargout_forwarding: s=%g c=%g match=%d\n', s, c, ok);
fprintf('__REPRO_SCORE__ 02b_compiler_varargout %d/1\n', ok);

function varargout = forward_wrapper(varargin)
    [varargout{1:nargout}] = inner_stats(varargin{:});
end

function [total_sum, n_items] = inner_stats(varargin)
    n_items = nargin;
    total_sum = 0;
    for k = 1:nargin
        total_sum = total_sum + varargin{k};
    end
end
