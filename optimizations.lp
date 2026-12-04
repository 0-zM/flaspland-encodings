%#include "encodings/optimization/delay-optimization.lp".
%#include "encodings/optimization/total-time-optimization.lp".
#include "encodings/optimization/makespan_soc.lp".

#minimize {T@0 : makespan(T)}.
#minimize {T@1 : sum_of_costs(T)}.
