"""Pairwise ELO arena. Pass model→score dict, get updated ratings."""
import math
from itertools import combinations

K = 32
INITIAL_ELO = 1200

class ArenaEngine:
    def __init__(self):
        self.elo    = {}   # model → float
        self.wins   = {}
        self.losses = {}
        self.draws  = {}

    def _init_model(self, m):
        if m not in self.elo:
            self.elo[m] = INITIAL_ELO
            self.wins[m] = self.losses[m] = self.draws[m] = 0

    def _expected(self, a, b):
        return 1 / (1 + math.pow(10, (self.elo[b] - self.elo[a]) / 400))

    def run(self, model_scores: dict[str, float]) -> list[dict]:
        for m in model_scores:
            self._init_model(m)

        matches = []
        for a, b in combinations(model_scores.keys(), 2):
            sa, sb = model_scores[a], model_scores[b]
            result = 1.0 if sa > sb else (0.0 if sb > sa else 0.5)

            ea = self._expected(a, b)
            self.elo[a] = round(self.elo[a] + K * (result - ea), 2)
            self.elo[b] = round(self.elo[b] + K * ((1 - result) - (1 - ea)), 2)

            if result == 1.0:
                self.wins[a] += 1; self.losses[b] += 1; winner = a
            elif result == 0.0:
                self.wins[b] += 1; self.losses[a] += 1; winner = b
            else:
                self.draws[a] += 1; self.draws[b] += 1; winner = "draw"

            matches.append({"a": a, "b": b, "winner": winner,
                            "elo_a": self.elo[a], "elo_b": self.elo[b]})
        return matches

    def leaderboard(self) -> list[dict]:
        return sorted([
            {"model": m, "elo": self.elo[m],
             "wins": self.wins[m], "losses": self.losses[m], "draws": self.draws[m]}
            for m in self.elo
        ], key=lambda x: x["elo"], reverse=True)
