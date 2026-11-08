
"""Registration of ranking strategies for BusBidder Spain."""

from typing import Callable

RANKING_STRATEGIES = {}


def register_ranking_strategy(name: str):
    """Register a ranking strategy using a decorator."""

    def decorator(strategy: Callable):
        if name in RANKING_STRATEGIES:
            raise ValueError(f"Strategy '{name}' is already registered.")

        RANKING_STRATEGIES[name] = strategy
        return strategy

    return decorator