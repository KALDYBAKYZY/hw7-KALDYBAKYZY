| Method | State / action | Sweep / pass / update | Paper result | Program result | Difference | Explanation |
| --- | --- | --- | --- | --- | --- | --- |
| model_based | T(A,hit,B) | model | 0.666667 | 0.666667 | 0.000000 | match |
| model_based | T(A,hit,END) | model | 0.333333 | 0.333333 | 0.000000 | match |
| model_based | R(A,hit,B) | model | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | R(A,hit,END) | model | -1.000000 | -1.000000 | 0.000000 | match |
| model_based | T(B,stick,END) | model | 1.000000 | 1.000000 | 0.000000 | match |
| model_based | R(B,stick,END) | model | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | T(C,hit,D) | model | 1.000000 | 1.000000 | 0.000000 | match |
| model_based | R(C,hit,D) | model | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | T(D,hit,E) | model | 1.000000 | 1.000000 | 0.000000 | match |
| model_based | R(D,hit,E) | model | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | T(E,stick,END) | model | 1.000000 | 1.000000 | 0.000000 | match |
| model_based | R(E,stick,END) | model | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | V(A) | sweep 1 | -0.333300 | -0.333333 | -0.000033 | paper value rounded to 4 decimals |
| model_based | V(B) | sweep 1 | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | V(C) | sweep 1 | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | V(D) | sweep 1 | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | V(E) | sweep 1 | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | V(A) | sweep 2 | -0.333300 | -0.333333 | -0.000033 | paper value rounded to 4 decimals |
| model_based | V(B) | sweep 2 | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | V(C) | sweep 2 | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | V(D) | sweep 2 | 0.000000 | 0.000000 | 0.000000 | match |
| model_based | V(E) | sweep 2 | 0.000000 | 0.000000 | 0.000000 | match |
| monte_carlo | N(A) | pass 1 | 3.000000 | 3 | 0.000000 | match |
| monte_carlo | V(A) | pass 1 | -0.333333 | -0.333333 | 0.000000 | match |
| monte_carlo | N(B) | pass 1 | 2.000000 | 2 | 0.000000 | match |
| monte_carlo | V(B) | pass 1 | 0.000000 | 0.000000 | 0.000000 | match |
| monte_carlo | N(C) | pass 1 | 1.000000 | 1 | 0.000000 | match |
| monte_carlo | V(C) | pass 1 | 0.000000 | 0.000000 | 0.000000 | match |
| monte_carlo | N(D) | pass 1 | 1.000000 | 1 | 0.000000 | match |
| monte_carlo | V(D) | pass 1 | 0.000000 | 0.000000 | 0.000000 | match |
| monte_carlo | N(E) | pass 1 | 1.000000 | 1 | 0.000000 | match |
| monte_carlo | V(E) | pass 1 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(A) | update 1 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(B) | update 2 | 0.100000 | 0.100000 | 0.000000 | match |
| td0 | V(A) | update 3 | -0.100000 | -0.100000 | 0.000000 | match |
| td0 | V(C) | update 4 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(D) | update 5 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(E) | update 6 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(A) | update 7 | -0.080000 | -0.080000 | 0.000000 | match |
| td0 | V(B) | update 8 | -0.010000 | -0.010000 | -0.000000 | match |
| td0 | V(A) | update 9 | -0.073000 | -0.073000 | -0.000000 | match |
| td0 | V(B) | update 10 | 0.091000 | 0.091000 | 0.000000 | match |
| td0 | V(A) | update 11 | -0.165700 | -0.165700 | -0.000000 | match |
| td0 | V(C) | update 12 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(D) | update 13 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(E) | update 14 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(A) | update 15 | -0.140030 | -0.140030 | -0.000000 | match |
| td0 | V(B) | update 16 | -0.018100 | -0.018100 | -0.000000 | match |
| td0 | V(A) | after pass 1 | -0.080000 | -0.080000 | 0.000000 | match |
| td0 | V(A) | after pass 2 | -0.140030 | -0.140030 | -0.000000 | match |
| td0 | V(B) | after pass 1 | -0.010000 | -0.010000 | -0.000000 | match |
| td0 | V(B) | after pass 2 | -0.018100 | -0.018100 | -0.000000 | match |
| td0 | V(C) | after pass 1 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(C) | after pass 2 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(D) | after pass 1 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(D) | after pass 2 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(E) | after pass 1 | 0.000000 | 0.000000 | 0.000000 | match |
| td0 | V(E) | after pass 2 | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(A,hit) | update 1 | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(B,stick) | update 2 | 0.100000 | 0.100000 | 0.000000 | match |
| q_learning | Q(A,hit) | update 3 | -0.100000 | -0.100000 | 0.000000 | match |
| q_learning | Q(C,hit) | update 4 | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(D,hit) | update 5 | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(E,stick) | update 6 | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(A,hit) | update 7 | -0.080000 | -0.080000 | 0.000000 | match |
| q_learning | Q(B,stick) | update 8 | -0.010000 | -0.010000 | -0.000000 | match |
| q_learning | Q(A,hit) | update 9 | -0.072000 | -0.072000 | -0.000000 | match |
| q_learning | Q(B,stick) | update 10 | 0.091000 | 0.091000 | 0.000000 | match |
| q_learning | Q(A,hit) | update 11 | -0.164800 | -0.164800 | 0.000000 | match |
| q_learning | Q(C,hit) | update 12 | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(D,hit) | update 13 | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(E,stick) | update 14 | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(A,hit) | update 15 | -0.139220 | -0.139220 | 0.000000 | match |
| q_learning | Q(B,stick) | update 16 | -0.018100 | -0.018100 | -0.000000 | match |
| q_learning | Q(A,hit) | final | -0.139220 | -0.139220 | 0.000000 | match |
| q_learning | Q(A,stick) | final | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(B,hit) | final | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(B,stick) | final | -0.018100 | -0.018100 | -0.000000 | match |
| q_learning | Q(C,hit) | final | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(C,stick) | final | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(D,hit) | final | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(D,stick) | final | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(E,hit) | final | 0.000000 | 0.000000 | 0.000000 | match |
| q_learning | Q(E,stick) | final | 0.000000 | 0.000000 | 0.000000 | match |
