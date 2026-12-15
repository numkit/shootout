% xl01_ewise_fusion_f32.m — Single-precision elementwise transcendental chain + reduction
% Mirrors RunMat's flagship elementwise-math benchmark at 5M and 20M elements.

run_ewise_f32('M5', 5000001);
run_ewise_f32('M20', 20000000);

function run_ewise_f32(tier, pts)
    x = single(linspace(0, 4 * pi, pts));
    % Warmup
    chk = do_chain_f32(x(1:min(pts, 65536)));
    if isnan(chk), error('xl01 warmup NaN'); end

    trials = zeros(1, 5);
    sink = 0.0;
    for tr = 1:5
        t0 = tic;
        r = do_chain_f32(x);
        trials(tr) = toc(t0) * 1000.0;
        sink = sink + r;
        if tr == 1, chk = r; end
    end
    if isnan(sink), chk = NaN; end
    s_tr = sort(trials);
    med_ms = s_tr(3);
    min_ms = s_tr(1);
    spread = ((s_tr(5) - s_tr(1)) / max(med_ms, 1e-9)) * 100.0;
    fprintf('__SHOOTOUT_XL__ ewise_fusion_f32 %s N=%d %.6f %.6f %.2f %.12g\n', ...
        tier, pts, med_ms, min_ms, spread, chk);
end

function m = do_chain_f32(x)
    y0 = sin(x) .* exp(-x / single(10));
    y1 = y0 .* cos(x / single(4)) + single(0.25) .* (y0 .^ 2);
    y2 = tanh(y1) + single(0.1) .* y1;
    m = double(mean(y2, 'all'));
end
