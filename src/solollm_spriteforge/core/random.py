from __future__ import annotations

import random


def seeded_random(seed: int) -> random.Random:
    return random.Random(int(seed))

