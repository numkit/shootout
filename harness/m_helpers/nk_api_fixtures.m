function F = nk_api_fixtures()
% NK_API_FIXTURES  Deterministic, compact 5-axis input fixture bank (`0BSD`).
    persistent cached;
    if ~isempty(cached)
        F = cached;
        return;
    end

    s = struct();

    s.scal     = 3.5;
    s.row      = [4.0, -1.5, 2.0, 7.25, 0.5];
    s.col      = [3.0; -2.0; 5.5; 1.25; -0.5];
    s.mat      = [4.0, -1.0, 2.5, 0.5;
                 -2.0,  5.0, 1.0, 3.0;
                  1.5,  0.5, 6.0, -1.5];
    s.mat2     = [1.0,  2.0, -0.5, 1.5;
                  3.0, -1.0,  2.0, 0.5;
                 -0.5,  1.5,  1.0, 2.5];
    s.sq       = [5.0,  1.0, -0.5, 0.2;
                  0.8,  4.5,  1.2, -0.4;
                 -0.3,  0.9,  6.0,  0.7;
                  0.4, -0.6,  0.5,  3.8];
    s.spd      = s.sq' * s.sq + 2.0 * eye(4);
    s.rhs4     = [1.5; -2.0; 3.25; 0.75];
    s.nd3      = reshape([1.5, -2.0, 3.0, 0.5, 4.0, -1.0, ...
                          2.5,  1.0, -3.5, 2.0, 0.25, 5.0], 2, 3, 2);

    s.e00      = zeros(0, 0);
    s.e03      = zeros(0, 3);
    s.e30      = zeros(3, 0);
    s.e203     = zeros(2, 0, 3);

    s.nan_row  = [2.0, NaN, -1.5, 4.0, NaN];
    s.nan_mat  = [1.0, NaN,  3.0;
                  4.0, 2.0,  NaN;
                  NaN, 5.0, -1.0];
    s.inf_vec  = [-Inf, -1.0, 0.0, 2.5, Inf, NaN];

    s.sng      = single(s.mat);
    s.sng_row  = single(s.row);
    s.sng_sq   = single(s.sq);
    s.cplx     = [2.0 + 1.0i, -1.0 + 0.5i, 0.5 - 1.5i;
                  0.5 - 0.5i,  3.0 + 2.0i, -1.5 + 1.0i;
                 -1.0 + 2.0i,  0.25 - 1.0i, 4.0 - 0.5i];
    s.cplx_row = [1.0 - 2.0i, -3.0 + 4.0i, 0.0 + 1.5i, 2.0 + 0.0i];
    try
        s.sp = sparse([1, 3, 2, 4, 1, 4], [1, 1, 2, 3, 4, 4], ...
                      [4.0, -1.5, 3.0, 2.5, 0.5, 5.0], 4, 4);
    catch
        s.sp = [];
    end
    try
        s.sp_spd = s.sp' * s.sp + 2.0 * speye(4);
    catch
        s.sp_spd = [];
    end
    s.i32      = int32([12, -5, 0, 27; -9, 18, 4, -3]);
    s.i16      = int16([100, -40, 25, 300; -15, 80, -200, 10]);
    s.u8       = uint8([10, 200, 55, 0; 128, 64, 255, 3]);
    s.log_row  = logical([1, 0, 1, 1, 0]);
    s.log_mat  = logical([1, 0, 1; 0, 0, 1; 1, 1, 0]);

    s.chr      = 'NumKit_R2025b_API';
    s.chr2d    = ['alpha'; 'bravo'; 'delta'];
    s.str_arr  = ["alpha", "Beta"; "GAMMA", "alpha"];
    try
        s.str_miss = ["one", string(NaN), "three", ""];
    catch
        s.str_miss = ["one", "two", "three", ""];
    end
    s.cstr     = {'pear', 'apple', 'orange', 'apple'};

    cached = s;
    F = s;
end
