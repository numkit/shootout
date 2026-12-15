function nk_conf_dump_var(name, val, depth)
% Engine-neutral line serializer for `out_*` conformance variables.
% Compatible with MATLAB, NumKit, and RunMat (avoids `isinteger`/`isfloat`
% which are absent in RunMat v0.7.4).
    if nargin < 3
        depth = 0;
    end
    cls = class(val);
    sz = size(val);
    sp = logical(issparse(val));

    fprintf('__VAR_BEGIN__ %s\n', name);
    fprintf('CLASS %s\n', cls);
    fprintf('SIZE %d', numel(sz));
    for k = 1:numel(sz)
        fprintf(' %d', sz(k));
    end
    fprintf('\n');
    fprintf('SPARSE %d\n', double(sp));

    if depth > 4
        fprintf('KIND opaque\n');
        fprintf('__VAR_END__\n');
        return;
    end

    if sp
        [ii, jj, vv] = find(val);
        nnz_cnt = numel(vv);
        if islogical(vv)
            fprintf('KIND sparse_logical %d\n', nnz_cnt);
            for k = 1:nnz_cnt
                fprintf('%d %d %d\n', ii(k), jj(k), double(vv(k)));
            end
        else
            isc = ~isreal(val);
            fprintf('KIND sparse_float %d %d\n', nnz_cnt, double(isc));
            for k = 1:nnz_cnt
                nk_print_complex_pair(real(double(vv(k))), imag(double(vv(k))), isc, ii(k), jj(k));
            end
        end
        fprintf('__VAR_END__\n');
        return;
    end

    n = numel(val);
    is_int_cls = any(strcmp(cls, {'int8', 'int16', 'int32', 'int64', 'uint8', 'uint16', 'uint32', 'uint64'}));
    is_flt_cls = any(strcmp(cls, {'double', 'single'}));

    if islogical(val)
        fprintf('KIND logical %d\n', n);
        flat = val(:);
        for k = 1:n
            fprintf('%d\n', double(flat(k)));
        end
    elseif is_int_cls
        fprintf('KIND integer %d\n', n);
        flat = val(:);
        is_u64 = strcmp(cls, 'uint64');
        for k = 1:n
            if is_u64
                fprintf('%s\n', sprintf('%u', flat(k)));
            else
                fprintf('%s\n', sprintf('%d', flat(k)));
            end
        end
    elseif is_flt_cls
        isc = ~isreal(val);
        fprintf('KIND float %d %d\n', n, double(isc));
        flat = val(:);
        for k = 1:n
            r = double(real(flat(k)));
            im = double(imag(flat(k)));
            if isc
                fprintf('%s %s\n', nk_fmt_num(r), nk_fmt_num(im));
            else
                fprintf('%s\n', nk_fmt_num(r));
            end
        end
    elseif ischar(val)
        cp = double(val(:));
        fprintf('KIND char %d\n', numel(cp));
        for k = 1:numel(cp)
            fprintf('%d\n', cp(k));
        end
    elseif isstring(val)
        fprintf('KIND string %d\n', n);
        flat = val(:);
        for k = 1:n
            s = flat(k);
            is_miss = false;
            try
                is_miss = ismissing(s);
            catch
                is_miss = false;
            end
            if is_miss
                fprintf('MISSING\n');
            else
                cp = double(char(s));
                fprintf('CP %d', numel(cp));
                for j = 1:numel(cp)
                    fprintf(' %d', cp(j));
                end
                fprintf('\n');
            end
        end
    elseif iscell(val)
        fprintf('KIND cell %d\n', n);
        fprintf('__VAR_END__\n');
        for k = 1:n
            child_name = sprintf('%s{%d}', name, k);
            nk_conf_dump_var(child_name, val{k}, depth + 1);
        end
        return;
    elseif isstruct(val)
        fns = fieldnames(val);
        fprintf('KIND struct %d %d\n', n, numel(fns));
        for j = 1:numel(fns)
            fprintf('FIELD %s\n', fns{j});
        end
        fprintf('__VAR_END__\n');
        for k = 1:n
            for j = 1:numel(fns)
                fn = fns{j};
                child_name = sprintf('%s(%d).%s', name, k, fn);
                nk_conf_dump_var(child_name, val(k).(fn), depth + 1);
            end
        end
        return;
    else
        fprintf('KIND object\n');
    end

    fprintf('__VAR_END__\n');
end

function s = nk_fmt_num(x)
    if isnan(x)
        s = 'NaN';
    elseif isinf(x)
        if x > 0
            s = 'Inf';
        else
            s = '-Inf';
        end
    elseif x == 0 && (1 / x) < 0
        s = '-0.0';
    else
        s = sprintf('%.17g', x);
    end
end

function nk_print_complex_pair(r, im, isc, row, col)
    if isc
        fprintf('%d %d %s %s\n', row, col, nk_fmt_num(r), nk_fmt_num(im));
    else
        fprintf('%d %d %s\n', row, col, nk_fmt_num(r));
    end
end
