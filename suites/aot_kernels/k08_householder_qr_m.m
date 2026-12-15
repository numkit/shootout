function chk = k08_householder_qr_m()
% k08_householder_qr_m — Pure .m Householder QR factorization (96x96 matrix)
    n = 96;
    A = zeros(n, n);
    for j = 1:n
        for i = 1:n
            A(i, j) = sin(double(i) * 0.37 + double(j) * 0.71) + 0.1 * cos(double(i - j));
            if i == j
                A(i, j) = A(i, j) + 2.0;
            end
        end
    end
    v = zeros(n, 1);
    for k = 1:(n - 1)
        norm2 = 0.0;
        for i = k:n
            val = A(i, k);
            norm2 = norm2 + val * val;
        end
        alpha = sqrt(norm2);
        if alpha > 1e-14
            if A(k, k) >= 0.0
                alpha = -alpha;
            end
            v(k) = A(k, k) - alpha;
            v_norm2 = v(k) * v(k);
            for i = (k + 1):n
                v(i) = A(i, k);
                v_norm2 = v_norm2 + v(i) * v(i);
            end
            if v_norm2 > 1e-28
                beta = 2.0 / v_norm2;
                for j = k:n
                    dot_vj = 0.0;
                    for i = k:n
                        dot_vj = dot_vj + v(i) * A(i, j);
                    end
                    scale = beta * dot_vj;
                    for i = k:n
                        A(i, j) = A(i, j) - scale * v(i);
                    end
                end
            end
        end
    end
    diag_sum = 0.0;
    for i = 1:n
        diag_sum = diag_sum + abs(A(i, i));
    end
    chk = diag_sum;
end
