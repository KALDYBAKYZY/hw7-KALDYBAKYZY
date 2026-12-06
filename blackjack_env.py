import gymnasium as gym

from learners import END

MAX_ACTIONS = 100


def make_env():
    return gym.make("Blackjack-v1", natural=False, sab=False)


def to_state(obs):
    return (int(obs[0]), int(obs[1]), int(obs[2]))


def state_name(s):
    if s == END:
        return END
    return f"({s[0]},{s[1]},{s[2]})"


class Dealer:
    def __init__(self, env, seed):
        self.env = env
        self.seed = seed
        self.first = True

    def reset(self):
        if self.first:
            self.first = False
            obs, _ = self.env.reset(seed=self.seed)
        else:
            obs, _ = self.env.reset()
        return to_state(obs)


def play_game(dealer, choose_action, game_number, on_transition=None):
    s = dealer.reset()
    transitions = []
    for step in range(1, MAX_ACTIONS + 1):
        a = choose_action(s)
        obs, reward, terminated, truncated, _ = dealer.env.step(a)
        done = terminated or truncated
        s2 = END if done else to_state(obs)
        t = {
            "game": game_number, "step": step, "state": s, "action": a,
            "next_state": s2, "reward": float(reward), "terminal": done,
            "raw_next_obs": to_state(obs),
        }
        transitions.append(t)
        if on_transition is not None:
            on_transition(t)
        if done:
            return {"transitions": transitions, "reward": float(reward), "cutoff": False}
        s = s2
    return {"transitions": transitions, "reward": None, "cutoff": True}