from collections import defaultdict

END = "END"
STICK = 0
HIT = 1
ACTIONS = (STICK, HIT)
ACTION_NAMES = {STICK: "stick", HIT: "hit"}


def learn_model(transitions):
    pair_counts = defaultdict(int)
    triple_counts = defaultdict(int)
    reward_sums = defaultdict(float)
    for t in transitions:
        s, a, s2, r = t["state"], t["action"], t["next_state"], t["reward"]
        pair_counts[(s, a)] += 1
        triple_counts[(s, a, s2)] += 1
        reward_sums[(s, a, s2)] += r
    T = {}
    R = {}
    for (s, a, s2), n in triple_counts.items():
        T[(s, a, s2)] = n / pair_counts[(s, a)]
        R[(s, a, s2)] = reward_sums[(s, a, s2)] / n
    return {
        "pair_counts": dict(pair_counts),
        "triple_counts": dict(triple_counts),
        "T": T,
        "R": R,
    }


def successor_index(model):
    index = defaultdict(list)
    for (s, a, s2), p in model["T"].items():
        index[(s, a)].append((s2, p))
    return index


def successors(model, s, a):
    return [(s2, p) for (x, y, s2), p in model["T"].items() if x == s and y == a]


def evaluate_policy(model, policy, states, gamma=1.0, max_sweeps=2, tol=None):
    index = successor_index(model)
    V = {s: 0.0 for s in states}
    observed = {s for s in states if (s, policy(s)) in model["pair_counts"]}
    missing = [s for s in states if s not in observed]
    history = [dict(V)]
    converged = False
    affected = set()
    for _ in range(max_sweeps):
        new_V = {}
        for s in states:
            if s not in observed:
                new_V[s] = None
                continue
            a = policy(s)
            total = 0.0
            for s2, p in index[(s, a)]:
                if s2 == END:
                    v2 = 0.0
                else:
                    v2 = V.get(s2)
                    if v2 is None:
                        v2 = 0.0
                        affected.add(s)
                total += p * (model["R"][(s, a, s2)] + gamma * v2)
            new_V[s] = total
        delta = max(
            (abs(new_V[s] - (V[s] or 0.0)) for s in observed),
            default=0.0,
        )
        V = new_V
        history.append(dict(V))
        if tol is not None and delta < tol:
            converged = True
            break
    return {
        "history": history,
        "missing": missing,
        "affected": sorted(affected),
        "converged": converged,
        "sweeps": len(history) - 1,
    }


def split_episodes(transitions):
    episodes = []
    current = []
    for t in transitions:
        current.append(t)
        if t["terminal"]:
            episodes.append(current)
            current = []
    if current:
        episodes.append(current)
    return episodes


def monte_carlo(episodes, gamma=1.0):
    returns = defaultdict(list)
    visits = []
    for ep in episodes:
        G = 0.0
        ep_returns = []
        for t in reversed(ep):
            G = t["reward"] + gamma * G
            ep_returns.append((t, G))
        for t, G in reversed(ep_returns):
            returns[t["state"]].append(G)
            visits.append({"game": t["game"], "step": t["step"], "state": t["state"], "return": G})
    V = {s: sum(g) / len(g) for s, g in returns.items()}
    N = {s: len(g) for s, g in returns.items()}
    return {"returns": dict(returns), "V": V, "N": N, "visits": visits}


def td0(transitions, V, alpha=0.1, gamma=1.0, pass_number=1, start_index=1):
    records = []
    for i, t in enumerate(transitions, start=start_index):
        s, s2, r = t["state"], t["next_state"], t["reward"]
        old = V.get(s, 0.0)
        v2 = 0.0 if s2 == END else V.get(s2, 0.0)
        target = r + gamma * v2
        new = old + alpha * (target - old)
        V[s] = new
        records.append({
            "update": i, "pass": pass_number, "game": t["game"], "step": t["step"],
            "state": s, "next_state": s2, "old": old, "reward": r,
            "next_value": v2, "target": target, "new": new,
        })
    return records


def best_q(Q, s):
    if s == END:
        return 0.0
    return max(Q.get((s, a), 0.0) for a in ACTIONS)


def q_learning(transitions, Q, alpha=0.1, gamma=1.0, pass_number=1, start_index=1):
    records = []
    for i, t in enumerate(transitions, start=start_index):
        s, a, s2, r = t["state"], t["action"], t["next_state"], t["reward"]
        old = Q.get((s, a), 0.0)
        m = best_q(Q, s2)
        target = r + gamma * m
        new = old + alpha * (target - old)
        Q[(s, a)] = new
        records.append({
            "update": i, "pass": pass_number, "game": t["game"], "step": t["step"],
            "state": s, "action": a, "next_state": s2, "old": old, "reward": r,
            "max_next": m, "target": target, "new": new,
        })
    return records