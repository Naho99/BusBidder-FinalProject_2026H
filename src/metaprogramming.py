# Registration of ranking strategies for BusBidder Spain.

from typing import Callable

RANKING_STRATEGIES = {}

def get_ranking_strategy(name: str):
    """Retrieve a registered ranking strategy by name."""
    if name not in RANKING_STRATEGIES:
        raise ValueError(
            f"Unknown ranking strategy: '{name}'"
        )

    return RANKING_STRATEGIES[name]

def register_ranking_strategy(name: str):
    """Register a ranking strategy using a decorator."""

    def decorator(strategy: Callable):
        """Register a strategy under a unique name and return the original function."""
        if name in RANKING_STRATEGIES:
            raise ValueError(f"Strategy '{name}' is already registered.")

        RANKING_STRATEGIES[name] = strategy
        return strategy

    return decorator