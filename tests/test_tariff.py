"""Unit tests for tariff configuration."""
from dataclasses import dataclass

from tariff import TariffConfig, DEFAULT_TARIFF


def test_default_tariff_matches_original_constants():
    t = DEFAULT_TARIFF
    assert t.base_tiers == ((10, 200), (50, 350), (100, 500))
    assert t.base_over == 500
    assert t.per_km_over == 5
    assert t.weight_tiers == ((1, 0), (5, 100), (20, 300))
    assert t.weight_over_base == 300
    assert t.per_kg_over == 50
    assert t.type_multipliers == {"standard": 1.0, "express": 1.5, "same_day": 2.0}
    assert t.default_type == "standard"
    assert t.fragile_extra == 150
    assert t.insurance_rate == 0.01
    assert t.insurance_max == 500
    assert t.min_cost == 300


def test_alternative_tariff_via_subclass():
    @dataclass(frozen=True)
    class CheapTariff(TariffConfig):
        min_cost: int = 100
        fragile_extra: int = 50

    assert CheapTariff().min_cost == 100
    assert CheapTariff().fragile_extra == 50
    # Base class is not affected
    assert TariffConfig().min_cost == 300
    assert TariffConfig().fragile_extra == 150