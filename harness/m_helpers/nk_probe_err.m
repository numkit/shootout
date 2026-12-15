function nk_probe_err(fn_name, axis_id, probe_id, nout, thunk)
% NK_PROBE_ERR  Execute one isolated negative API call signature (Axis 'E')
% that MUST throw a catchable runtime error in MATLAB.
    if nargin < 5
        error('nk_probe_err: requires 5 args');
    end
    if nout < 0 || nout > 8
        error('nk_probe_err: unsupported nout=%d (expected 0..8)', nout);
    end
    fprintf('__NKA_BEGIN__ %s|%s|%s %d %.3e\n', fn_name, axis_id, probe_id, nout, 0);
    try
        switch nout
            case 0
                thunk();
            case 1
                [y1] = thunk(); %#ok<NASGU>
            case 2
                [y1, y2] = thunk(); %#ok<ASGLU>
            case 3
                [y1, y2, y3] = thunk(); %#ok<ASGLU>
            case 4
                [y1, y2, y3, y4] = thunk(); %#ok<ASGLU>
            case 5
                [y1, y2, y3, y4, y5] = thunk(); %#ok<ASGLU>
            case 6
                [y1, y2, y3, y4, y5, y6] = thunk(); %#ok<ASGLU>
            case 7
                [y1, y2, y3, y4, y5, y6, y7] = thunk(); %#ok<ASGLU>
            case 8
                [y1, y2, y3, y4, y5, y6, y7, y8] = thunk(); %#ok<ASGLU>
        end
        fprintf('__NKA_UNEXPECTED_OK__\n');
    catch ME
        id = '';
        try, id = ME.identifier; catch, id = ''; end
        msg = strrep(strrep(ME.message, char(10), ' '), char(13), ' ');
        is_undef_exc = (~isempty(strfind(id, 'UndefinedFunction')) || ...
                        ~isempty(strfind(msg, 'Undefined function')) || ...
                        ~isempty(strfind(msg, 'Unrecognized function or variable'))) && ...
                       isempty(strfind(msg, 'for input arguments of type'));
        is_invalid_undef = false;
        if is_undef_exc
            allow_undef = strcmp(fn_name, 'eval') || strcmp(fn_name, 'evalin') || ...
                          strcmp(fn_name, 'feval') || strcmp(fn_name, 'nargin') || ...
                          strcmp(fn_name, 'nargout') || strcmp(fn_name, 'import');
            fn_missing = false;
            try
                fn_missing = isempty(which(fn_name));
            catch
                fn_missing = ~isempty(strfind(msg, [': ' fn_name])) || ...
                             ~isempty(strfind(msg, ['''' fn_name '''']));
            end
            self_named = ~isempty(strfind(msg, ['''' fn_name ''''])) || ...
                         ~isempty(strfind(msg, ['@' fn_name])) || ...
                         ~isempty(strfind(msg, [': ' fn_name]));
            in_thunk = false;
            try
                in_thunk = ~isempty(ME.stack) && ...
                           (strncmp(ME.stack(1).name, '@', 1) || strncmp(ME.stack(1).name, '__anon', 6));
            catch
                in_thunk = false;
            end
            if fn_missing && self_named
                is_invalid_undef = true;
            elseif in_thunk && ~self_named && ~allow_undef
                is_invalid_undef = true;
            end
        end
        if is_invalid_undef
            fprintf('__NKA_UNDEF_ERR__ %s\n', msg);
        else
            fprintf('__NKA_EXPECTED_ERR__ %s\n', msg);
        end
    end
    fprintf('__NKA_END__\n');
end
