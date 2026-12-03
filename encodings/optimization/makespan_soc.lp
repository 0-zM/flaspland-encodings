% end(Z,C,LAT).
% drive(Z,C',C,N)

% assuming we visit the goal cell once and only once

travel_time(Z, N-T_s) :- end(Z, C, _), start(Z, _, T_s, _), drive(Z, C, N).

makespan(T) :- T = #max {T_t, Z : travel_time(Z, T_t)}, T != #inf.
makespan(h+1) :- #inf = #max {T_t, Z : travel_time(Z, T_t)}.

sum_of_costs(T) :- T = #sum {T_t, Z : travel_time(Z, T_t)}.

%#show makespan/1.
%#show sum_of_costs/1.