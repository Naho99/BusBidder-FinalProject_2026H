"""Metaprogramming utilities for BusBidder Spain.

Demonstrates bounded numeric descriptors and registration of ranking strategies.
"""

from typing import Any, Callable, Dict


# Reusable Python helpers for validation and ranking strategies.
class BoundedPositiveNumber:
    """Validate numeric attributes against inclusive minimum and maximum bounds."""

    def __init__(self, min_val: float = 0.0, max_val: float = 10000.0):
        self.min_val = min_val
        self.max_val = max_val

    def __set_name__(self, owner: Any, name: str) -> None:
        self.private_name = f"_{name}"

    def __get__(self, instance: Any, owner: Any) -> Any:
        if instance is None:
            return self
        return getattr(instance, self.private_name, None)

    def __set__(self, instance: Any, value: Any) -> None:
        if not isinstance(value, (int, float)):
            raise TypeError(
                f"Attribute {self.private_name[1:]} must be a number."
            )
        if not self.min_val <= value <= self.max_val:
            raise ValueError(
                f"Attribute {self.private_name[1:]} must be between "
                f"{self.min_val} and {self.max_val}."
            )
        setattr(instance, self.private_name, value)


RANKING_STRATEGIES: Dict[str, Callable[..., Any]] = {}


def register_ranking_strategy(name: str) -> Callable[..., Any]:
    """Register a ranking strategy class or function under a unique name."""

    def decorator(strategy: Callable[..., Any]) -> Callable[..., Any]:
        if name in RANKING_STRATEGIES:
            raise ValueError(f"Strategy '{name}' is already registered.")
        RANKING_STRATEGIES[name] = strategy
        return strategy

    return decorator