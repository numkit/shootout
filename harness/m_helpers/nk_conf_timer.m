function ms = nk_conf_timer(action)
% Persistent stopwatch surviving `clearvars` inside individual test scripts.
    persistent t0;
    if strcmp(action, 'start')
        t0 = tic;
        ms = 0;
    else
        if isempty(t0)
            ms = 0;
        else
            ms = toc(t0) * 1000.0;
        end
    end
end
