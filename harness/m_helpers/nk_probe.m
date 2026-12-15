function nk_probe(fn_name, axis_id, probe_id, nout, thunk, tol)
% NK_PROBE  Execute one isolated positive API call signature and dump all `nout` outputs.
    if nargin < 6
        tol = 1e-11;
    end
    if nout < 0 || nout > 8
        error('nk_probe: unsupported nout=%d (expected 0..8)', nout);
    end
    fprintf('__NKA_BEGIN__ %s|%s|%s %d %.3e\n', fn_name, axis_id, probe_id, nout, tol);
    try
        switch nout
            case 0
                thunk();
            case 1
                [y1] = thunk();
                nk_conf_dump_var('y1', y1, 0);
            case 2
                [y1, y2] = thunk();
                nk_conf_dump_var('y1', y1, 0);
                nk_conf_dump_var('y2', y2, 0);
            case 3
                [y1, y2, y3] = thunk();
                nk_conf_dump_var('y1', y1, 0);
                nk_conf_dump_var('y2', y2, 0);
                nk_conf_dump_var('y3', y3, 0);
            case 4
                [y1, y2, y3, y4] = thunk();
                nk_conf_dump_var('y1', y1, 0);
                nk_conf_dump_var('y2', y2, 0);
                nk_conf_dump_var('y3', y3, 0);
                nk_conf_dump_var('y4', y4, 0);
            case 5
                [y1, y2, y3, y4, y5] = thunk();
                nk_conf_dump_var('y1', y1, 0);
                nk_conf_dump_var('y2', y2, 0);
                nk_conf_dump_var('y3', y3, 0);
                nk_conf_dump_var('y4', y4, 0);
                nk_conf_dump_var('y5', y5, 0);
            case 6
                [y1, y2, y3, y4, y5, y6] = thunk();
                nk_conf_dump_var('y1', y1, 0);
                nk_conf_dump_var('y2', y2, 0);
                nk_conf_dump_var('y3', y3, 0);
                nk_conf_dump_var('y4', y4, 0);
                nk_conf_dump_var('y5', y5, 0);
                nk_conf_dump_var('y6', y6, 0);
            case 7
                [y1, y2, y3, y4, y5, y6, y7] = thunk();
                nk_conf_dump_var('y1', y1, 0);
                nk_conf_dump_var('y2', y2, 0);
                nk_conf_dump_var('y3', y3, 0);
                nk_conf_dump_var('y4', y4, 0);
                nk_conf_dump_var('y5', y5, 0);
                nk_conf_dump_var('y6', y6, 0);
                nk_conf_dump_var('y7', y7, 0);
            case 8
                [y1, y2, y3, y4, y5, y6, y7, y8] = thunk();
                nk_conf_dump_var('y1', y1, 0);
                nk_conf_dump_var('y2', y2, 0);
                nk_conf_dump_var('y3', y3, 0);
                nk_conf_dump_var('y4', y4, 0);
                nk_conf_dump_var('y5', y5, 0);
                nk_conf_dump_var('y6', y6, 0);
                nk_conf_dump_var('y7', y7, 0);
                nk_conf_dump_var('y8', y8, 0);
        end
        fprintf('__NKA_OK__\n');
    catch ME
        msg = strrep(strrep(ME.message, char(10), ' '), char(13), ' ');
        fprintf('__NKA_ERR__ %s\n', msg);
    end
    fprintf('__NKA_END__\n');
end
