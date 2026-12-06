import csv
import os
import platform
import random
import sys
from collections import defaultdict

import gymnasium
import matplotlib
import numpy

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from blackjack_env import MAX_ACTIONS, Dealer, make_env, play_game, state_name
from learners import (
    ACTION_NAMES, ACTIONS, END, HIT, STICK,
    evaluate_policy, learn_model, monte_carlo, q_learning, td0,
)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "outputs")
LOG_DIR = os.path.join(OUT, "game-logs")
FIXED_DIR = os.path.join(OUT, "fixed-policy")
Q_DIR = os.path.join(OUT, "q-learning")

GAMMA = 1.0
ALPHA = 0.1
FIXED_SEEDS = [11, 22, 33]
FIXED_GAMES = 10_000
CHECKPOINTS = [100, 1_000, 10_000]
TOLERANCE = 1e-6
MAX_SWEEPS = 10_000
Q_SEEDS = [11, 22, 33]
EVAL_SEEDS = {11: 1011, 22: 1022, 33: 1033}
Q_GAMES = 50_000
EPSILONS = [0.2, 0.0]
EVAL_GAMES = 10_000
BLOCK = 1_000
SUMS = list(range(4, 22))
DEALER = list(range(1, 11))


def baseline(s):
    return HIT if s[0] < 20 else STICK


def fmt(x, digits=4):
    if x is None:
        return "—"
    return f"{x:.{digits}f}"


def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def obs_cols(s):
    if s == END:
        return [END, "", ""]
    return [s[0], s[1], s[2]]


def grid_md(title, cell):
    lines = [f"**{title}**", "", "| sum \\ dealer | " + " | ".join(str(d) for d in DEALER) + " |",
             "| --- | " + " | ".join("---" for _ in DEALER) + " |"]
    for p in SUMS:
        lines.append(f"| {p} | " + " | ".join(cell(p, d) for d in DEALER) + " |")
    lines.append("")
    return lines


def save_versions():
    text = [
        f"python {platform.python_version()}",
        f"gymnasium {gymnasium.__version__}",
        f"numpy {numpy.__version__}",
        f"matplotlib {matplotlib.__version__}",
        "environment Blackjack-v1, natural=False, sab=False",
    ]
    with open(os.path.join(OUT, "versions.txt"), "w") as f:
        f.write("\n".join(text) + "\n")
    print("\n".join(text))


def collect_fixed_games(seed):
    dealer = Dealer(make_env(), seed)
    games = [play_game(dealer, baseline, g) for g in range(1, FIXED_GAMES + 1)]
    rows = []
    for res in games:
        for t in res["transitions"]:
            rows.append([seed, t["game"], t["step"]] + obs_cols(t["state"]) +
                        [ACTION_NAMES[t["action"]], t["reward"]] + obs_cols(t["next_state"]) +
                        [t["terminal"], res["cutoff"]])
    write_csv(os.path.join(LOG_DIR, f"fixed_policy_seed{seed}.csv"),
              ["seed", "game", "step", "player_sum", "dealer_showing", "usable_ace", "action", "reward",
               "next_player_sum", "next_dealer_showing", "next_usable_ace", "terminal", "cutoff"], rows)
    return games


def run_fixed_policy():
    print("\n=== Part D1: fixed-policy evaluation ===")
    convergence = []
    cutoff_rows = []
    compare_rows = []
    for seed in FIXED_SEEDS:
        games = collect_fixed_games(seed)
        cutoffs = [g for g in games if g["cutoff"]]
        cutoff_rows.append([seed, len(cutoffs)])
        V_td = {}
        processed = 0
        snapshots = {}
        for n in CHECKPOINTS:
            for res in games[processed:n]:
                td0(res["transitions"], V_td, alpha=ALPHA, gamma=GAMMA)
            processed = n
            part = games[:n]
            trans = [t for g in part for t in g["transitions"]]
            episodes = [g["transitions"] for g in part if not g["cutoff"]]
            visits = defaultdict(int)
            for t in trans:
                visits[t["state"]] += 1
            states = sorted(visits)
            model = learn_model(trans)
            mb = evaluate_policy(model, baseline, states, gamma=GAMMA, max_sweeps=MAX_SWEEPS, tol=TOLERANCE)
            mc = monte_carlo(episodes, gamma=GAMMA)
            V_mb = mb["history"][-1]
            convergence.append([seed, n, mb["sweeps"], mb["converged"], len(mb["missing"]),
                                len(mb["affected"])])
            print(f"seed {seed}, {n} games: model-based sweeps {mb['sweeps']}, converged {mb['converged']}, "
                  f"states {len(states)}, missing {len(mb['missing'])}, affected {len(mb['affected'])}")
            snapshots[n] = {
                "visits": dict(visits), "mb": V_mb, "mc": mc["V"], "td": dict(V_td),
                "missing": set(mb["missing"]), "affected": set(mb["affected"]),
                "stick_seen": {s for s in states if (s, STICK) in model["pair_counts"]},
                "hit_seen": {s for s in states if (s, HIT) in model["pair_counts"]},
            }
        write_fixed_outputs(seed, snapshots)
        final = snapshots[CHECKPOINTS[-1]]["visits"]
        ranked = sorted(final, key=lambda s: (-final[s], s))
        picks = [("frequent", s) for s in ranked[:5]] + [("rare", s) for s in ranked[-5:]]
        for kind, s in picks:
            for n in CHECKPOINTS:
                snap = snapshots[n]
                compare_rows.append([seed, kind, state_name(s), n, snap["visits"].get(s, 0),
                                     snap["mb"].get(s), snap["mc"].get(s), snap["td"].get(s)])
    write_csv(os.path.join(FIXED_DIR, "model_based_convergence.csv"),
              ["seed", "games", "sweeps", "converged", "missing_states", "affected_states"], convergence)
    write_csv(os.path.join(FIXED_DIR, "cutoffs.csv"), ["seed", "cutoff_games"], cutoff_rows)
    write_csv(os.path.join(FIXED_DIR, "compare_frequent_rare.csv"),
              ["seed", "kind", "state", "games", "visits", "model_based", "monte_carlo", "td0"], compare_rows)
    return convergence, cutoff_rows


def write_fixed_outputs(seed, snapshots):
    rows = []
    md = [f"# Fixed policy (hit below 20) - seed {seed}", "",
          "Cells show the estimate. `—` = state never visited, so no estimate (not zero).", ""]
    for n in CHECKPOINTS:
        snap = snapshots[n]
        for s in sorted(snap["visits"]):
            status = "observed"
            if s in snap["missing"]:
                status = "policy action unobserved"
            elif s in snap["affected"]:
                status = "affected by missing successor"
            rows.append([seed, n, s[0], s[1], s[2], snap["visits"][s],
                         snap["mb"].get(s), snap["mc"].get(s), snap["td"].get(s), status,
                         s in snap["hit_seen"], s in snap["stick_seen"]])
        md.append(f"## After {n} games")
        md.append("")
        for ace in (1, 0):
            label = "usable ace" if ace else "no usable ace"
            md += grid_md(f"Visits, {label}",
                          lambda p, d: str(snap["visits"].get((p, d, ace), 0)) if snap["visits"].get((p, d, ace)) else "—")
            for key, name in (("mb", "Model-based"), ("mc", "Monte Carlo"), ("td", "TD(0)")):
                md += grid_md(f"{name} V, {label}",
                              lambda p, d, k=key: fmt(snap[k].get((p, d, ace))))
    write_csv(os.path.join(FIXED_DIR, f"values_seed{seed}.csv"),
              ["seed", "games", "player_sum", "dealer_showing", "usable_ace", "visits", "model_based",
               "monte_carlo", "td0", "model_status", "hit_observed", "stick_observed"], rows)
    with open(os.path.join(FIXED_DIR, f"tables_seed{seed}.md"), "w") as f:
        f.write("\n".join(md) + "\n")


def greedy(Q, s, rng):
    qh = Q.get((s, HIT), 0.0)
    qs = Q.get((s, STICK), 0.0)
    if qh == qs:
        return rng.choice(ACTIONS)
    return HIT if qh > qs else STICK


def train_q(seed, epsilon):
    dealer = Dealer(make_env(), seed)
    rng = random.Random(seed)
    Q = {}
    N = defaultdict(int)

    def choose(s):
        if epsilon > 0 and rng.random() < epsilon:
            return rng.choice(ACTIONS)
        return greedy(Q, s, rng)

    def learn(t):
        q_learning([t], Q, alpha=ALPHA, gamma=GAMMA)
        N[(t["state"], t["action"])] += 1

    rewards = []
    cutoffs = 0
    for g in range(1, Q_GAMES + 1):
        res = play_game(dealer, choose, g, on_transition=learn)
        if res["cutoff"]:
            cutoffs += 1
        else:
            rewards.append(res["reward"])
    return Q, N, rewards, cutoffs


def evaluate(choose_factory, eval_seed):
    dealer = Dealer(make_env(), eval_seed)
    choose = choose_factory()
    wins = losses = draws = cutoffs = 0
    total = 0.0
    for g in range(1, EVAL_GAMES + 1):
        res = play_game(dealer, choose, g)
        if res["cutoff"]:
            cutoffs += 1
            continue
        r = res["reward"]
        total += r
        if r > 0:
            wins += 1
        elif r < 0:
            losses += 1
        else:
            draws += 1
    played = EVAL_GAMES - cutoffs
    return {"wins": wins, "losses": losses, "draws": draws, "cutoffs": cutoffs,
            "mean": total / played if played else None}


def write_q_outputs(tag, Q, N):
    states = sorted({s for (s, _) in N} | {s for (s, _) in Q})
    rows = []
    for s in states:
        qh, qs = Q.get((s, HIT), 0.0), Q.get((s, STICK), 0.0)
        nh, ns = N.get((s, HIT), 0), N.get((s, STICK), 0)
        g = "tie" if qh == qs else ("hit" if qh > qs else "stick")
        rows.append([s[0], s[1], s[2], qh, nh, qs, ns, g])
    write_csv(os.path.join(Q_DIR, f"{tag}_q_table.csv"),
              ["player_sum", "dealer_showing", "usable_ace", "Q_hit", "N_hit", "Q_stick", "N_stick", "greedy"],
              rows)

    def policy_cell(p, d, ace):
        s = (p, d, ace)
        if N.get((s, HIT), 0) + N.get((s, STICK), 0) == 0:
            return "·"
        qh, qs = Q.get((s, HIT), 0.0), Q.get((s, STICK), 0.0)
        return "=" if qh == qs else ("H" if qh > qs else "S")

    md = [f"# Q-learning greedy policy - {tag}", "",
          "H = hit, S = stick, = = tie, · = state never visited", ""]
    for ace in (1, 0):
        label = "usable ace" if ace else "no usable ace"
        md += grid_md(f"Greedy action, {label}", lambda p, d: policy_cell(p, d, ace))
        md += grid_md(f"Visits N(s,hit) / N(s,stick), {label}",
                      lambda p, d: f"{N.get(((p, d, ace), HIT), 0)}/{N.get(((p, d, ace), STICK), 0)}")
        md += grid_md(f"Q(s,hit) / Q(s,stick), {label}",
                      lambda p, d: (f"{fmt(Q.get(((p, d, ace), HIT)), 2)}/{fmt(Q.get(((p, d, ace), STICK)), 2)}"
                                    if N.get(((p, d, ace), HIT), 0) + N.get(((p, d, ace), STICK), 0) else "·"))
    with open(os.path.join(Q_DIR, f"{tag}_policy.md"), "w") as f:
        f.write("\n".join(md) + "\n")


def run_q_learning():
    print("\n=== Part D2: Q-learning ===")
    curves = {}
    results = []
    baseline_results = {}
    for epsilon in EPSILONS:
        for seed in Q_SEEDS:
            tag = f"seed{seed}_eps{epsilon}"
            Q, N, rewards, cutoffs = train_q(seed, epsilon)
            write_q_outputs(tag, Q, N)
            blocks = [sum(rewards[i:i + BLOCK]) / len(rewards[i:i + BLOCK])
                      for i in range(0, len(rewards), BLOCK)]
            curves[(seed, epsilon)] = blocks
            frozen = dict(Q)
            eval_seed = EVAL_SEEDS[seed]

            def q_factory(frozen=frozen, eval_seed=eval_seed):
                tie_rng = random.Random(eval_seed)
                return lambda s: greedy(frozen, s, tie_rng)

            ev = evaluate(q_factory, eval_seed)
            results.append([seed, f"Q-learning eps={epsilon}", eval_seed, ev["wins"], ev["losses"],
                            ev["draws"], ev["cutoffs"], ev["mean"], cutoffs, sum(rewards) / len(rewards)])
            print(f"{tag}: training mean {sum(rewards) / len(rewards):.4f}, eval mean {ev['mean']:.4f}, "
                  f"W/L/D {ev['wins']}/{ev['losses']}/{ev['draws']}, cutoffs train {cutoffs} eval {ev['cutoffs']}")
            if seed not in baseline_results:
                b = evaluate(lambda: baseline, eval_seed)
                baseline_results[seed] = b
                print(f"baseline eval seed {eval_seed}: mean {b['mean']:.4f}, "
                      f"W/L/D {b['wins']}/{b['losses']}/{b['draws']}")
    for seed in Q_SEEDS:
        b = baseline_results[seed]
        results.append([seed, "baseline hit below 20", EVAL_SEEDS[seed], b["wins"], b["losses"], b["draws"],
                        b["cutoffs"], b["mean"], "", ""])
    results.sort(key=lambda r: (r[0], r[1]))
    write_csv(os.path.join(Q_DIR, "evaluation.csv"),
              ["training_seed", "policy", "evaluation_seed", "wins", "losses", "draws", "cutoffs",
               "eval_mean_reward", "training_cutoffs", "training_mean_reward"], results)
    curve_rows = []
    for (seed, eps), blocks in curves.items():
        for i, m in enumerate(blocks, start=1):
            curve_rows.append([seed, eps, i, i * BLOCK, m])
    write_csv(os.path.join(Q_DIR, "training_curve.csv"),
              ["seed", "epsilon", "block", "games_end", "mean_reward"], curve_rows)
    plot_curves(curves, results)
    return results


def plot_curves(curves, results):
    fig, axes = plt.subplots(1, len(EPSILONS), figsize=(13, 4.8), sharey=True)
    colors = {11: "tab:blue", 22: "tab:orange", 33: "tab:green"}
    for ax, eps in zip(axes, EPSILONS):
        for seed in Q_SEEDS:
            blocks = curves[(seed, eps)]
            x = [(i + 1) * BLOCK for i in range(len(blocks))]
            ax.plot(x, blocks, color=colors[seed], linewidth=1.2, label=f"training, seed {seed}")
            ev = next(r for r in results if r[0] == seed and r[1] == f"Q-learning eps={eps}")
            ax.axhline(ev[7], color=colors[seed], linestyle="--", linewidth=1,
                       label=f"evaluation (greedy), seed {EVAL_SEEDS[seed]}")
            b = next(r for r in results if r[0] == seed and r[1].startswith("baseline"))
            ax.axhline(b[7], color=colors[seed], linestyle=":", linewidth=1,
                       label=f"baseline evaluation, seed {EVAL_SEEDS[seed]}")
        ax.set_title(f"Q-learning, epsilon = {eps}")
        ax.set_xlabel("training games")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel(f"mean reward per {BLOCK}-game block")
    axes[-1].legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(Q_DIR, "training_curve.png"), dpi=140)
    plt.close(fig)


def write_summary(convergence, cutoff_rows, results):
    md = ["# Part D summary", "", "## Model-based convergence", "",
          "| Seed | Games | Sweeps | Converged | States with unobserved policy action | Affected by missing successor |",
          "| --- | --- | --- | --- | --- | --- |"]
    for r in convergence:
        md.append("| " + " | ".join(str(x) for x in r) + " |")
    md += ["", "## Fixed-policy cut-offs", "", "| Seed | Cut-off games |", "| --- | --- |"]
    for r in cutoff_rows:
        md.append(f"| {r[0]} | {r[1]} |")
    md += ["", "## Frozen-policy evaluation (10,000 games each)", "",
           "| Training seed | Policy / epsilon | Evaluation seed | Wins | Losses | Draws | Cut-offs | Mean reward |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in results:
        md.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} | {r[7]:.4f} |")
    with open(os.path.join(OUT, "part-d-summary.md"), "w") as f:
        f.write("\n".join(md) + "\n")


def main():
    for d in (OUT, LOG_DIR, FIXED_DIR, Q_DIR):
        os.makedirs(d, exist_ok=True)
    save_versions()
    convergence, cutoff_rows = run_fixed_policy()
    results = run_q_learning()
    write_summary(convergence, cutoff_rows, results)
    print("\nSaved outputs to outputs/ (see outputs/part-d-summary.md)")


if __name__ == "__main__":
    sys.exit(main())