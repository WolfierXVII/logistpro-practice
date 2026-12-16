"""Tariff configuration for LogistPro delivery cost calculator.

All magic numbers from the original LogistPro2024.py are extracted here
so that prices can be changed in one place without touching the logic.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class TariffConfig:
    """Immutable tariff configuration."""

    # Base cost by distance: tuple of (max_distance, base_cost).
    # If distance exceeds the last threshold, base_over is used
    # plus per_km_over for each km above the last threshold.
    base_tiers: tuple = ((10, 200), (50, 350), (100, 500))
    base_over: int = 500
    per_km_over: int = 5

    # Weight surcharge tiers: tuple of (max_weight, surcharge).
    # If weight exceeds the last threshold, weight_over_base is used
    # plus per_kg_over for each kg above the last threshold.
    weight_tiers: tuple = ((1, 0), (5, 100), (20, 300))
    weight_over_base: int = 300
    per_kg_over: int = 50

    # Delivery type multipliers. Unknown types fall back to default_type.
    type_multipliers: dict = field(
        default_factory=lambda: {"standard": 1.0, "express": 1.5, "same_day": 2.0}
    )
    default_type: str = "standard"

    # Extras
    fragile_extra: int = 150
    insurance_rate: float = 0.01
    insurance_max: int = 500
    min_cost: int = 300


# Default instance used by the calculator.
DEFAULT_TARIFF = TariffConfig()