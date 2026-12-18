from dataclasses import dataclass

"""Unit tests for DeliveryCalculator methods and pipeline."""
import pytest

from calculator import DeliveryCalculator
from models import DeliveryRequest
from tariff import TariffConfig


@pytest.fixture
def calc():
    return DeliveryCalculator()


# --- base_cost ---
@pytest.mark.parametrize("distance,expected", [
    (0, 200), (10, 200),
    (10.01, 350), (50, 350),
    (50.01, 500), (100, 500),
    (100.01, 500.05), (200, 1000),
])
def test_base_cost(calc, distance, expected):
    assert calc.base_cost(distance) == pytest.approx(expected)


# --- weight_surcharge ---
@pytest.mark.parametrize("weight,expected", [
    (0, 0), (1, 0),
    (1.01, 100), (5, 100),
    (5.01, 300), (20, 300),
    (20.01, 300.5), (30, 800),
])
def test_weight_surcharge(calc, weight, expected):
    assert calc.weight_surcharge(weight) == pytest.approx(expected)


# --- type_multiplier ---
@pytest.mark.parametrize("dtype,expected", [
    ("standard", 1.0),
    ("express", 1.5),
    ("same_day", 2.0),
    ("unknown", 1.0),
    ("", 1.0),
])
def test_type_multiplier(calc, dtype, expected):
    assert calc.type_multiplier(dtype) == expected


# --- fragile_extra ---
def test_fragile_extra(calc):
    assert calc.fragile_extra(True) == 150
    assert calc.fragile_extra(False) == 0


# --- insurance ---
@pytest.mark.parametrize("value,expected", [
    (0, 0),
    (-100, 0),
    (1000, 10),
    (10000, 100),
    (50000, 500),
    (100000, 500),  # capped
])
def test_insurance(calc, value, expected):
    assert calc.insurance(value) == pytest.approx(expected)


# --- order of operations ---
def test_multiplier_does_not_apply_to_fragile_and_insurance(calc):
    # base 200 (d=10) + weight 0 (w=1) = 200
    # * 2.0 (same_day) = 400
    # + 150 (fragile) = 550
    # + 100 (insurance 1% of 10000) = 650
    req = DeliveryRequest(
        distance=10, weight=1,
        delivery_type="same_day", fragile=True, value=10000,
    )
    assert calc.calculate(req) == 650.0


def test_minimum_cost_applies_last(calc):
    # tiny order: 200 base, 0 weight, standard -> 200 -> min 300
    req = DeliveryRequest(distance=5, weight=0.5)
    assert calc.calculate(req) == 300.0


def test_result_rounded_to_two_decimals(calc):
    # d=100.01 -> base 500.05, w=1 -> 0
    req = DeliveryRequest(distance=100.01, weight=1)
    assert calc.calculate(req) == 500.05


# --- alternative tariff (extensibility demo) ---
def test_calculator_accepts_alternative_tariff():
    @dataclass(frozen=True)
    class PremiumTariff(TariffConfig):
        min_cost: int = 500
        fragile_extra: int = 200

    calc = DeliveryCalculator(PremiumTariff())
    req = DeliveryRequest(distance=5, weight=0.5)
    assert calc.calculate(req) == 500.0  # min_cost from PremiumTariff

    req2 = DeliveryRequest(distance=5, weight=0.5, fragile=True)
    # base 200 + fragile 200 = 400 -> min 500
    assert calc.calculate(req2) == 500.0