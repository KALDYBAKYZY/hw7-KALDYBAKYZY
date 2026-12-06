# HW7 submission — Blackjack

Student: Zhaiylgan Gulnaz · CSS-4007 Artificial Intelligence · Fall 2026

## AI-use declaration

I used **Claude (Anthropic)** in this homework:

- to explain the assignment and the rules of Blackjack to me;
- to help with the worked solutions for Part A and Part B. I wrote all paper work by hand
  in my notebook and checked every step myself;
- to compress the scanned PDFs to under 25 MB;
- to write the Python code (`learners.py`, `paper_replay.py`, `blackjack_env.py`,
  `run_part_d.py`) and help draft this file. I ran all code on my own MacBook,
  checked the outputs and compared them with my paper results.

## Setup and reproduction

Versions (from `outputs/versions.txt`):

- Python 3.14.5 (macOS)
- gymnasium 1.4.0 — `Blackjack-v1`, `natural=False`, `sab=False`
- numpy 2.5.5
- matplotlib 3.11.2

Install:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Commands:

| Task | Command | Output |
| --- | --- | --- |
| Part C paper replay (standard library only) | `python paper_replay.py` | `outputs/paper-replay/` |
| Part D fixed-policy evaluation, Q-learning training and frozen-policy evaluation | `python run_part_d.py` | `outputs/game-logs/`, `outputs/fixed-policy/`, `outputs/q-learning/`, `outputs/part-d-summary.md` |

Files:

- `learners.py` — model-based learning + policy evaluation, every-visit Monte Carlo, TD(0), Q-learning.
  The same code is used in Part C and Part D.
- `blackjack_env.py` — runs Gymnasium games. Learners get only the observation
  `(player sum, dealer showing, usable ace)`, the action, the reward and the next observation.
  Terminal transitions are converted to `END`. The hidden card and internal state are never read.
- `paper_replay.py` — Part C.
- `run_part_d.py` — Part D.

Parameters everywhere: discount 1.0, learning rate 0.1, tables start at 0, `END` value 0.
Fixed policy: hit below 20, stick at 20 or 21.

## Part A — Count states and actions

Paper answers: [paper/part-a/](paper/part-a/)

Covers Blackjack, Durak, tic-tac-toe and Nim, plus the comparison table.

| Game | State count | Type of count | Legal actions in example |
| --- | --- | --- | --- |
| Blackjack | 10·10·2 = 200; Q-table 400 | exact for this representation, part of state | 2 |
| Durak | C(36,6) = 1 947 792; C(29,6) = 475 020 | exact for part of state | 6 (opening), 4 (defense) |
| Tic-tac-toe | 3^9 = 19 683 | upper bound | 5 |
| Nim | 3·4·5 = 60; ×2 = 120 | exact / encoding count | 9, 3, 0 |

## Part B — Paper calculations

Paper calculations for all four methods: [paper/part-b/](paper/part-b/)

The original paper work was committed before any learning code. Corrections are added as a
separate file next to the original; the original is kept unchanged.

Final paper results:

| State | Model-based V2 | Monte Carlo | TD(0), 2 passes | Q(s, policy action), 2 passes |
| --- | --- | --- | --- | --- |
| A | −0.3333 | −1/3 | −0.14003 | Q(A,hit) = −0.13922 |
| B | 0 | 0 | −0.0181 | Q(B,stick) = −0.0181 |
| C | 0 | 0 | 0 | Q(C,hit) = 0 |
| D | 0 | 0 | 0 | Q(D,hit) = 0 |
| E | 0 | 0 | 0 | Q(E,stick) = 0 |

## Part C — Reproduce the calculations

Command: `python paper_replay.py`. It reads only `data/paper-games.csv` and `data/states.csv`.
My paper numbers are in `data/paper-results.csv`.

Outputs: [outputs/paper-replay/](outputs/paper-replay/)

- `replay_log.txt` — full printed output (model, both sweeps, Monte Carlo returns, every TD and Q update, final tables)
- `model.csv`, `model_based_values.csv`, `monte_carlo.csv`, `td_updates.csv`, `q_updates.csv`, `q_final.csv`
- `comparison.md` / `comparison.csv` — all 84 compared values

**All 84 values match.** The only difference is V(A) in model-based: on paper I rounded −1/3 to −0.3333.

| Method | State / action | Sweep / pass / update | Paper result | Program result | Difference | Explanation |
| --- | --- | --- | --- | --- | --- | --- |
| model-based | T(A,hit,B) / T(A,hit,END) | model | 2/3, 1/3 | 0.666667, 0.333333 | 0 | match |
| model-based | R(B,stick,END) | model | 0 | 0.000000 | 0 | match (mean of +1 and −1) |
| model-based | V(A) | sweep 1 | −0.3333 | −0.333333 | −0.000033 | paper rounded to 4 decimals |
| model-based | V(A) | sweep 2 | −0.3333 | −0.333333 | −0.000033 | paper rounded to 4 decimals |
| Monte Carlo | V(A), N(A) | pass 1 | −1/3, 3 | −0.333333, 3 | 0 | match |
| Monte Carlo | V(B), N(B) | pass 1 | 0, 2 | 0.000000, 2 | 0 | match |
| TD(0) | V(A) | update 7 | −0.08 | −0.080000 | 0 | match |
| TD(0) | V(A) | update 15 | −0.14003 | −0.140030 | 0 | match |
| TD(0) | V(B) | update 16 | −0.0181 | −0.018100 | 0 | match |
| Q-learning | Q(A,hit) | update 9 | −0.072 | −0.072000 | 0 | match (max uses unobserved Q(B,hit) = 0) |
| Q-learning | Q(A,hit) | update 15 | −0.13922 | −0.139220 | 0 | match |
| Q-learning | Q(B,stick) | update 16 | −0.0181 | −0.018100 | 0 | match |

The full table with all 84 values is in `outputs/paper-replay/comparison.md`.

## Part D — Simulated games

Command: `python run_part_d.py` (about 25 seconds). Summary: [outputs/part-d-summary.md](outputs/part-d-summary.md)

### Fixed-policy value estimates

- Game logs: [outputs/game-logs/](outputs/game-logs/) — seeds 11, 22, 33, 10,000 games each.
  Columns: seed, game, step, observation, action, reward, next observation (`END` at game end), terminal flag, cut-off flag.
  The environment is seeded only at the first reset of each run.
- Value tables and visit counts after 100, 1,000 and 10,000 games:
  `outputs/fixed-policy/tables_seed11.md`, `tables_seed22.md`, `tables_seed33.md`
  (grids by player sum × dealer card, separately for usable ace and no usable ace; `—` = no estimate).
- Same numbers as CSV: `outputs/fixed-policy/values_seed*.csv`.
- Frequent vs rare states: `outputs/fixed-policy/compare_frequent_rare.csv`.
- Model-based convergence: `outputs/fixed-policy/model_based_convergence.csv`.

The same saved games, in the same order, are fed to all three methods.

**Model-based convergence.** Tolerance 0.000001, max 10,000 sweeps. All runs converged
in 5–12 sweeps. Values only flow forward (the player sum never goes down, and a usable ace can
only turn into a non-usable one), so a few sweeps are enough.

**Missing states and unobserved pairs.**

- After 100 games only 96–118 states were visited; after 1,000 games 243–247; after 10,000 games
  all 280 reachable decision observations (sums 4–21 without usable ace = 180, sums 12–21 with usable ace = 100).
- Unvisited states are shown as `—`. They are **not** set to 0, because 0 would look like a real estimate.
- The fixed policy never sticks below 20 and never hits at 20–21. So (s, stick) for sums 4–19 and
  (s, hit) for sums 20–21 are **unobserved pairs**. The CSV marks this in `hit_observed` / `stick_observed`.
  Policy evaluation does not need them, because it uses only the policy action.
- No state had a missing successor: every nonterminal next observation was later visited as a
  decision state, so no model-based value was affected by missing successor information.

**Differences between the methods.**

- **Model-based and Monte Carlo** are close on frequent states. Example, seed 11, state (20, 10, no ace),
  606 visits after 10,000 games: both give 0.4158.
- **TD(0)** with a fixed learning rate 0.1 keeps moving with the most recent games, so it is noisier.
  Same state: TD gives 0.4393.
- **Rare states** differ a lot. Example, seed 11, (4, 9, no ace), 1 visit: model-based −0.488,
  Monte Carlo +1.0 (one lucky game), TD 0.0. Monte Carlo uses only that one return.
  Model-based borrows information from the next states, which are visited much more often.
  TD made one update with a small step, so it is still close to 0.
- **More games → closer estimates.** Seed 11, (18, 10, no ace): after 100 games (6 visits) model-based −0.18,
  Monte Carlo 0.00; after 10,000 games (415 visits) −0.759 and −0.737.

No exact value reference is supplied, so I compare the methods with each other and across checkpoints.

### Q-learning and baseline evaluation

Training: 50,000 games per seed, learning rate 0.1, discount 1.0, epsilon 0.2 and epsilon 0.
Exploration picks hit or stick uniformly. Greedy ties are broken randomly with a seeded generator.
Evaluation: frozen table, greedy actions, no exploration, no updates, 10,000 new games.
The evaluation environment is restarted with the same seed for each policy.
Safety limit: 100 player actions per game.

| Training seed | Policy / epsilon | Evaluation seed | Wins | Losses | Draws | Cut-offs | Mean reward |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 11 | Q-learning ε = 0.2 | 1011 | 4228 | 4882 | 890 | 0 | −0.0654 |
| 11 | Q-learning ε = 0 | 1011 | 4100 | 4929 | 971 | 0 | −0.0829 |
| 11 | baseline (hit below 20) | 1011 | 2962 | 6462 | 576 | 0 | −0.3500 |
| 22 | Q-learning ε = 0.2 | 1022 | 4220 | 4919 | 861 | 0 | −0.0699 |
| 22 | Q-learning ε = 0 | 1022 | 4100 | 4975 | 925 | 0 | −0.0875 |
| 22 | baseline (hit below 20) | 1022 | 2935 | 6481 | 584 | 0 | −0.3546 |
| 33 | Q-learning ε = 0.2 | 1033 | 4124 | 5025 | 851 | 0 | −0.0901 |
| 33 | Q-learning ε = 0 | 1033 | 4098 | 4943 | 959 | 0 | −0.0845 |
| 33 | baseline (hit below 20) | 1033 | 2950 | 6496 | 554 | 0 | −0.3546 |

Training mean reward: ε = 0.2 → −0.143, −0.143, −0.140; ε = 0 → −0.076, −0.082, −0.084 (seeds 11, 22, 33).
There were no cut-offs in training, evaluation or the fixed-policy logs, so no games were excluded.

### Plots and learned policies

- Training curve: [outputs/q-learning/training_curve.png](outputs/q-learning/training_curve.png).
  Solid lines = training mean reward per 1,000-game block. Dashed = greedy evaluation.
  Dotted = baseline evaluation.
- Greedy hit/stick tables, visit counts N(s,hit)/N(s,stick) and Q-values, separately for usable ace
  and no usable ace: `outputs/q-learning/seed{11,22,33}_eps{0.2,0.0}_policy.md`
- Full Q-tables with counts: `outputs/q-learning/seed*_eps*_q_table.csv`
- Evaluation results: `outputs/q-learning/evaluation.csv`

![Training curve](outputs/q-learning/training_curve.png)

### Explain your results

**What each method learns.**

| Method | Learns | Task |
| --- | --- | --- |
| Model-based | a model (T̂, R̂), then state values | prediction: evaluates the supplied policy |
| Monte Carlo | state values from full returns | prediction: evaluates the supplied policy |
| TD(0) | state values from one-step targets | prediction: evaluates the supplied policy |
| Q-learning | action values Q(s, a) | control: chooses actions (greedy w.r.t. Q) |

The first three only say how good the fixed policy is. They cannot improve it.
Q-learning learns values for both actions, so it can pick the better one.

**Terminal transitions.** At `END` the continuation value is 0. So the TD target is just the reward,
and the Q-learning target is the reward with no max over next actions. Monte Carlo returns stop at the
end of the game. In Blackjack all non-zero rewards come at the terminal step, so these terminal updates
carry all the information back to earlier states. Gymnasium returns an observation at the end of the game,
but I convert it to `END`, so it is never used as a real state.

**Usable aces.** With a usable ace a hit cannot bust immediately: if the total goes over 21 the ace
becomes 1. So hitting is safer. The learned tables show this: with a usable ace Q-learning hits at
higher sums (for example soft 17 and soft 18 are mostly H), while without an ace it often sticks
at 13–16 when the dealer shows a weak card (for example (13, 6, no ace): Q(stick) −0.10 > Q(hit) −0.44, seed 11, ε = 0.2).
This is why the usable-ace flag must be part of the state.

**Exploration and coverage.**

- With ε = 0.2, both actions were tried in every visited state (seed 11: no state with N(s,hit) = 0 or N(s,stick) = 0).
  The estimates are more reliable, but 20% random moves lower the training reward (about −0.14).
- With ε = 0 there is no exploration branch. Only random tie-breaking tries new actions. Seed 11: 21 states never
  tried hit and 1 never tried stick. Once an action looks worse, it is almost never tried again.
  Example (20, 6, no ace): hit was tried only once. The training reward is higher (about −0.08),
  because the agent does not waste moves on random actions.
- Rare states (for example small sums with a usable ace, fewer than 20 visits) have noisy Q-values,
  so the greedy action there can be wrong. An untried action keeps Q = 0, which does **not** mean it is good.

**Variation across seeds.** Evaluation means are −0.065 to −0.090 for Q-learning and −0.350 to −0.355 for the
baseline. ε = 0.2 was best for seeds 11 and 22, but for seed 33 ε = 0 was slightly better (−0.0845 vs −0.0901).
So the difference between ε = 0.2 and ε = 0 is small and depends on the seed. The training curves are
also noisy, because each block has only 1,000 games.

**Did Q-learning improve on the baseline?** Yes, for all 3 seeds and both epsilons. The baseline loses about
0.35 per game because it hits at 18 and 19, where most cards bust. Q-learning learned to stick much earlier,
so its mean reward is about −0.07 to −0.09 and it wins about 41–42% of games instead of 29–30%.
It is still negative: Blackjack favours the dealer, and 50,000 games is finite training, so the learned
policy is not guaranteed to be optimal.