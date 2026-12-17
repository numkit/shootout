% xl08_stencil2d_f32.m — Pure single-precision (f32) vectorized 2D 5-point stencil
% Zero double arrays inside compute loops; tests array slicing + f32 wgpu/CPU fusion.

run_stencil_f32('N512_S10', 512, 10);
run_stencil_f32('N1024_S15', 1024, 15);

function run_stencil_f32(tier, n, steps)
    r = reshape(single(1:n), [n, 1]) * single(0.01);
    c = reshape(single(1:n), [1, n]) * single(0.013);
    U0 = sin(r + c);

    % Warmup on small slice
    Uw = U0(1:64, 1:64);
    Uw = run_stencil_steps(Uw, 2);
    chk_w = double(mean(Uw, 'all'));
    if isnan(chk_w), error('xl08 warmup NaN'); end

    trials = zeros(1, 3);
    sink = 0.0;
    chk = 0.0;
    for tr = 1:3
        t0 = tic;
        U = run_stencil_steps(U0, steps);
        trials(tr) = toc(t0) * 1000.0;
        res = double(mean(U, 'all'));
        sink = sink + res;
        if tr == 1, chk = res; end
    end
    if isnan(sink), chk = NaN; end
    s_tr = sort(trials);
    med_ms = s_tr(2);
    min_ms = s_tr(1);
    spread = ((s_tr(3) - s_tr(1)) / max(med_ms, 1e-9)) * 100.0;
    shape_str = sprintf('%dx%d,S=%d', n, n, steps);
    fprintf('__SHOOTOUT_XL__ stencil2d_f32 %s %s %.6f %.6f %.2f %.12g\n', ...
        tier, shape_str, med_ms, min_ms, spread, chk);
end

function U = run_stencil_steps(U0, steps)
    U = U0;
    w = single(0.2);
    for s = 1:steps
        U(2:end-1, 2:end-1) = w .* ( ...
            U(2:end-1, 2:end-1) + U(1:end-2, 2:end-1) + U(3:end, 2:end-1) ...
            + U(2:end-1, 1:end-2) + U(2:end-1, 3:end));
    end
end
