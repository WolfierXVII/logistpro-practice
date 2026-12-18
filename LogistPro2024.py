# delivery cost calculator module
# company: LogistPro
# author: ivanov
# refactored by: <твоё имя>
# date: 2026-12-16
# version: 1.5
#
# Backward-compatible facade for the LogistPro delivery cost calculator.
# The actual implementation lives in:
#   - tariff.py     - tariff configuration (TariffConfig, DEFAULT_TARIFF)
#   - models.py     - DeliveryRequest
#   - validators.py - input validation and parsing
#   - calculator.py - DeliveryCalculator
#
# Public API preserved: calc_delivery, calculate, format_result,
# validate, get_base, get_weight_surcharge, get_mult.

from typing import Any, Optional

from calculator import DeliveryCalculator
from tariff import DEFAULT_TARIFF
from validators import parse_request, validate_raw

_calc = DeliveryCalculator(DEFAULT_TARIFF)


def validate(data: Any) -> bool:
    """Backward-compatible input validation."""
    return validate_raw(data)


def get_base(distance: float) -> float:
    """Backward-compatible base cost by distance."""
    return _calc.base_cost(distance)


def get_weight_surcharge(w: float) -> float:
    """Backward-compatible weight surcharge."""
    return _calc.weight_surcharge(w)


def get_mult(t: str) -> float:
    """Backward-compatible type multiplier."""
    return _calc.type_multiplier(t)


def calc_delivery(data: Any) -> Optional[float]:
    """Calculate delivery cost in rubles, or None for invalid input."""
    request = parse_request(data)
    if request is None:
        return None
    return _calc.calculate(request)


def calculate(data: Any) -> Optional[float]:
    """Alias for calc_delivery, kept for backward compatibility."""
    return calc_delivery(data)


def format_result(cost: Optional[float]) -> str:
    """Pretty-print result."""
    if cost is None:
        return "error: invalid input"
    return str(cost) + " rub"


# ---- test block ----
if __name__ == '__main__':
    tests = [
        {'distance': 5, 'weight': 0.5, 'type': 'standard'},
        {'distance': 25, 'weight': 3, 'type': 'express'},
        {'distance': 150, 'weight': 25, 'type': 'same_day', 'fragile': True, 'value': 10000},
        {'distance': 10, 'weight': 1, 'type': 'standard'},
        {'distance': 50, 'weight': 5, 'type': 'standard'},
        {'distance': 100, 'weight': 20, 'type': 'standard'},
        {'distance': 0, 'weight': 0, 'type': 'standard'},
    ]
    for tc in tests:
        print(tc, '->', calc_delivery(tc))