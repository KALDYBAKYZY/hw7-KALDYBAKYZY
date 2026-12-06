import csv
import os
from fractions import Fraction

from learners import (
    ACTION_NAMES, ACTIONS, END, HIT, STICK,
    evaluate_policy, learn_model, monte_carlo, q_learning, split_episodes, td0,
)

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "outputs", "paper-replay")
GAMMA = 1.0
ALPHA = 0.1
TOLERANCE = 1e-9

lines = []


def log(text=""):
    print(text)
    lines.append(text)


def fmt(x):
    if x is None:
        return "missing"
    if isinstance(x, int):
        return str(x)
    return f"{x:.6f}"


def read_states():
    states = {}
    with open(os.path.join(DATA, "states.csv"), newline="") as f:
        for row in csv.DictReader(f):
            states[row["label"]] = {
                "player_sum": int(row["player_sum"]),
                "dealer_showing": int(row["dealer_showing"]),
                "usable_ace": int(row["usable_ace"]),
            }
    return states


def read_games():
    games = []
    with open(os.path.join(DATA, "paper-games.csv"), newline="") as f:
        for row in csv.DictReader(f):
            games.append({
                "game": int(row["game"]),
                "step": int(row["step"]),
                "state": row["state"],
                "action": int(row["action"]),
                "next_state": row["next_state"],
                "reward": float(row["reward"]),
                "terminal": row["terminated"].strip().lower() == "true",
            })
    return games


def read_paper():
    paper = {}
    with open(os.path.join(DATA, "paper-results.csv"), newline="") as f:
        for row in csv.DictReader(f):
            paper[(row["method"], row["item"], row["step"])] = float(Fraction(row["paper_value"]))
    return paper


def write_csv(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    os.makedirs(OUT, exist_ok=True)
    states = read_states()
    labels = list(states)
    transitions = read_games()
    paper = read_paper()
    program = {}

    def policy(s):
        return HIT if states[s]["player_sum"] < 20 else STICK

    log("HW7 Part C - fixed-history replay")
    log(f"gamma = {GAMMA}, alpha = {ALPHA}, tables start at 0, END value = 0")
    log("Policy: hit below 20, stick at 20 or 21")
    log()
    log("States:")
    for s in labels:
        info = states[s]
        log(f"  {s}: sum {info['player_sum']}, dealer {info['dealer_showing']}, "
            f"usable ace {info['usable_ace']}, policy {ACTION_NAMES[policy(s)]}")
    log()
    log("Transitions:")
    for t in transitions:
        log(f"  game {t['game']} step {t['step']}: {t['state']} -{ACTION_NAMES[t['action']]}-> "
            f"{t['next_state']} r = {fmt(t['reward'])}")

    log()
    log("=" * 60)
    log("Method 1: model-based learning")
    log("=" * 60)
    model = learn_model(transitions)
    model_rows = []
    log("(s, a)        count  s'    count(s,a,s')  T_hat     R_hat")
    for (s, a, s2), n in sorted(model["triple_counts"].items(), key=lambda x: (x[0][0], x[0][1], x[0][2])):
        pc = model["pair_counts"][(s, a)]
        T = model["T"][(s, a, s2)]
        R = model["R"][(s, a, s2)]
        an = ACTION_NAMES[a]
        log(f"({s}, {an:<5})   {pc:<5}  {s2:<5} {n:<14} {fmt(T)}  {fmt(R)}")
        model_rows.append([s, an, pc, s2, n, T, R])
        program[("model_based", f"T({s},{an},{s2})", "model")] = T
        program[("model_based", f"R({s},{an},{s2})", "model")] = R
    unobserved = [(s, a) for s in labels for a in ACTIONS if (s, a) not in model["pair_counts"]]
    log("Unobserved pairs: " + ", ".join(f"({s}, {ACTION_NAMES[a]})" for s, a in unobserved))
    for s, a in unobserved:
        model_rows.append([s, ACTION_NAMES[a], 0, "unobserved", 0, "", ""])
    write_csv("model.csv", ["state", "action", "count_sa", "next_state", "count_sas", "T_hat", "R_hat"], model_rows)

    result = evaluate_policy(model, policy, labels, gamma=GAMMA, max_sweeps=2)
    history = result["history"]
    log()
    log("Policy evaluation, 2 synchronous sweeps from V0 = 0")
    log("State  " + "  ".join(f"V{k:<9}" for k in range(len(history))))
    for s in labels:
        log(f"{s:<6} " + "  ".join(f"{fmt(h[s]):<10}" for h in history))
    for k in (1, 2):
        for s in labels:
            program[("model_based", f"V({s})", f"sweep {k}")] = history[k][s]
    write_csv("model_based_values.csv", ["state", "V0", "V1", "V2"],
              [[s] + [h[s] for h in history] for s in labels])

    log()
    log("=" * 60)
    log("Method 2: direct evaluation (every-visit Monte Carlo)")
    log("=" * 60)
    episodes = split_episodes(transitions)
    mc = monte_carlo(episodes, gamma=GAMMA)
    for v in mc["visits"]:
        log(f"  game {v['game']} step {v['step']}: state {v['state']} return {fmt(v['return'])}")
    log("State  returns              N   sum        V")
    mc_rows = []
    for s in labels:
        g = mc["returns"].get(s, [])
        rs = ", ".join(fmt(x) for x in g)
        total = sum(g)
        V = mc["V"].get(s)
        N = mc["N"].get(s, 0)
        log(f"{s:<6} {rs:<20} {N:<3} {fmt(total):<10} {fmt(V)}")
        mc_rows.append([s, " ".join(str(x) for x in g), N, total, V])
        program[("monte_carlo", f"N({s})", "pass 1")] = N
        program[("monte_carlo", f"V({s})", "pass 1")] = V
    write_csv("monte_carlo.csv", ["state", "returns", "N", "sum", "V"], mc_rows)

    log()
    log("=" * 60)
    log("Method 3: TD(0), 2 passes")
    log("=" * 60)
    V = {s: 0.0 for s in labels}
    td_records = []
    for p in (1, 2):
        recs = td0(transitions, V, alpha=ALPHA, gamma=GAMMA, pass_number=p,
                   start_index=len(td_records) + 1)
        td_records.extend(recs)
        for s in labels:
            program[("td0", f"V({s})", f"after pass {p}")] = V[s]
    log("#   pass game  s  old        r          V(s')      target     new")
    for r in td_records:
        log(f"{r['update']:<3} {r['pass']:<4} {r['game']:<5} {r['state']}  {fmt(r['old']):<10} "
            f"{fmt(r['reward']):<10} {fmt(r['next_value']):<10} {fmt(r['target']):<10} {fmt(r['new'])}")
        program[("td0", f"V({r['state']})", f"update {r['update']}")] = r["new"]
    log("Final TD(0) values:")
    for s in labels:
        log(f"  {s}: after pass 1 {fmt(program[('td0', f'V({s})', 'after pass 1')])}, "
            f"after pass 2 {fmt(program[('td0', f'V({s})', 'after pass 2')])}")
    write_csv("td_updates.csv",
              ["update", "pass", "game", "step", "state", "next_state", "old_V", "reward",
               "next_V", "target", "new_V"],
              [[r["update"], r["pass"], r["game"], r["step"], r["state"], r["next_state"],
                r["old"], r["reward"], r["next_value"], r["target"], r["new"]] for r in td_records])

    log()
    log("=" * 60)
    log("Method 4: Q-learning, 2 passes, fresh Q-table")
    log("=" * 60)
    Q = {(s, a): 0.0 for s in labels for a in ACTIONS}
    q_records = []
    for p in (1, 2):
        recs = q_learning(transitions, Q, alpha=ALPHA, gamma=GAMMA, pass_number=p,
                          start_index=len(q_records) + 1)
        q_records.extend(recs)
    log("#   pass game  (s, a)       old        r          maxQ(s')   target     new")
    for r in q_records:
        an = ACTION_NAMES[r["action"]]
        log(f"{r['update']:<3} {r['pass']:<4} {r['game']:<5} ({r['state']}, {an:<5})   {fmt(r['old']):<10} "
            f"{fmt(r['reward']):<10} {fmt(r['max_next']):<10} {fmt(r['target']):<10} {fmt(r['new'])}")
        program[("q_learning", f"Q({r['state']},{an})", f"update {r['update']}")] = r["new"]
    touched = {(r["state"], r["action"]) for r in q_records}
    log("Final Q-table:")
    log("State  Q(hit)               Q(stick)             greedy")
    q_rows = []
    for s in labels:
        qh, qs = Q[(s, HIT)], Q[(s, STICK)]
        if abs(qh - qs) < TOLERANCE:
            greedy = "tie"
        else:
            greedy = "hit" if qh > qs else "stick"
        mh = "" if (s, HIT) in touched else " (unobserved)"
        ms = "" if (s, STICK) in touched else " (unobserved)"
        log(f"{s:<6} {fmt(qh) + mh:<20} {fmt(qs) + ms:<20} {greedy}")
        q_rows.append([s, qh, (s, HIT) in touched, qs, (s, STICK) in touched, greedy])
        program[("q_learning", f"Q({s},hit)", "final")] = qh
        program[("q_learning", f"Q({s},stick)", "final")] = qs
    write_csv("q_updates.csv",
              ["update", "pass", "game", "step", "state", "action", "next_state", "old_Q",
               "reward", "max_next_Q", "target", "new_Q"],
              [[r["update"], r["pass"], r["game"], r["step"], r["state"], ACTION_NAMES[r["action"]],
                r["next_state"], r["old"], r["reward"], r["max_next"], r["target"], r["new"]]
               for r in q_records])
    write_csv("q_final.csv", ["state", "Q_hit", "hit_observed", "Q_stick", "stick_observed", "greedy"], q_rows)

    log()
    log("=" * 60)
    log("Paper vs program")
    log("=" * 60)
    comp_rows = []
    bad = 0
    for key, pv in paper.items():
        method, item, step = key
        prog = program.get(key)
        if prog is None:
            diff = None
            note = "not produced by program"
            bad += 1
        else:
            diff = prog - pv
            if abs(diff) < TOLERANCE:
                note = "match"
            elif abs(diff) < 5e-5:
                note = "paper value rounded to 4 decimals"
            else:
                note = "MISMATCH - check paper"
                bad += 1
        comp_rows.append([method, item, step, pv, prog, diff, note])
    log(f"{'method':<12} {'item':<16} {'step':<13} {'paper':<10} {'program':<10} {'diff':<10} note")
    for m, item, step, pv, prog, diff, note in comp_rows:
        log(f"{m:<12} {item:<16} {step:<13} {fmt(pv):<10} {fmt(prog):<10} {fmt(diff):<10} {note}")
    log()
    log(f"Compared {len(comp_rows)} values, problems: {bad}")
    write_csv("comparison.csv",
              ["method", "item", "step", "paper", "program", "difference", "explanation"], comp_rows)
    with open(os.path.join(OUT, "comparison.md"), "w") as f:
        f.write("| Method | State / action | Sweep / pass / update | Paper result | "
                "Program result | Difference | Explanation |\n")
        f.write("| --- | --- | --- | --- | --- | --- | --- |\n")
        for m, item, step, pv, prog, diff, note in comp_rows:
            f.write(f"| {m} | {item} | {step} | {fmt(pv)} | {fmt(prog)} | {fmt(diff)} | {note} |\n")

    with open(os.path.join(OUT, "replay_log.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print()
    print(f"Saved outputs to {os.path.relpath(OUT, ROOT)}/")


if __name__ == "__main__":
    main()