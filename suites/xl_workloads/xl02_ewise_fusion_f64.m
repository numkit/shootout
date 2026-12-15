% xl02_ewise_fusion_f64.m — Double-precision elementwise transcendental chain + reduction

run_ewise_f64('M5', 5000001);
run_ewise_f64('M20', 20000000);

function run_ewise_f64(tier, pts)
    x = linspace(0.0, 4.0 * pi, pts);
    chk = do_chain_f64(x(1:min(pts, 65536)));
    if isnan(chk), error('xl02 warmup NaN'); end

    trials = zeros(1, 5);
    sink = 0.0;
    for tr = 1:5
        t0 = tic;
        r = do_chain_f64(x);
        trials(tr) = toc(t0) * 1000.0;
        sink = sink + r;
        if tr == 1, chk = r; end
    end
    if isnan(sink), chk = NaN; end
    s_tr = sort(trials);
    med_ms = s_tr(3);
    min_ms = s_tr(1);
    spread = ((s_tr(5) - s_tr(1)) / max(med_ms, 1e-9)) * 100.0;
    fprintf('__SHOOTOUT_XL__ ewise_fusion_f64 %s N=%d %.6f %.6f %.2f %.12g\n', ...
        tier, pts, med_ms, min_ms, spread, chk);
end

function m = do_chain_f64(x)
    y0 = sin(x) .* exp(-x / 10.0);
    y1 = y0 .* cos(x / 4.0) + 0.25 .* (y0 .^ 2);
    y2 = tanh(y1) + 0.1 .* y1;
    m = mean(y2, 'all');
end
