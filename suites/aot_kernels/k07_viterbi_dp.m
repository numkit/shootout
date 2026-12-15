function chk = k07_viterbi_dp()
% k07_viterbi_dp — Trellis Viterbi dynamic programming (K = 32 states, T = 400 steps)
    k_states = 32;
    steps = 400;
    trans = zeros(k_states, k_states);
    for j = 1:k_states
        for i = 1:k_states
            d = double(i - j);
            trans(i, j) = -0.05 * d * d - 0.01 * sin(double(i + 2 * j));
        end
    end
    dp = zeros(1, k_states);
    dp_next = zeros(1, k_states);
    for i = 1:k_states
        dp(i) = -0.1 * double(i);
    end
    for t = 1:steps
        obs_phase = 0.13 * double(t);
        for j = 1:k_states
            best = -1e30;
            for i = 1:k_states
                cand = dp(i) + trans(i, j);
                if cand > best
                    best = cand;
                end
            end
            emit = -0.2 * abs(sin(obs_phase - 0.1 * double(j)));
            dp_next(j) = best + emit;
        end
        for j = 1:k_states
            dp(j) = dp_next(j);
        end
    end
    best_score = dp(1);
    for j = 2:k_states
        if dp(j) > best_score
            best_score = dp(j);
        end
    end
    chk = best_score;
end
