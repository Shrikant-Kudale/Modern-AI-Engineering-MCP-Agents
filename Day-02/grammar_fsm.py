"""Token masking over a finite-state grammar: {"priority": "low"|"high"}."""
from __future__ import annotations

import random

GRAMMAR: dict[str, dict[str, str]] = {
    "start": {'{"priority": ': "value"},
    "value": {'"low"': "close", '"high"': "close"},
    "close": {"}": "done"},
}


def constrained_generate(scores: dict[str, float], seed: int = 0) -> str:
    """Sample only grammar-legal tokens, weighted by the model's scores."""
    rng, state, output = random.Random(seed), "start", []
    while state != "done":
        legal = list(GRAMMAR[state])
        weights = [max(scores.get(token, 0.0), 1e-9) for token in legal]
        token = rng.choices(legal, weights=weights, k=1)[0]
        output.append(token)
        state = GRAMMAR[state][token]
    return "".join(output)


if __name__ == "__main__":
    # "urgent!!" scores highest but is illegal, so it can never be emitted.
    print(constrained_generate({"urgent!!": 99.0, '"high"': 3.0, '"low"': 1.0}))
