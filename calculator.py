"""Delivery cost calculator.

All pricing rules live here as methods, one method per rule.
Tariff constants are read from TariffConfig.
"""
from models import DeliveryRequest
from tariff import TariffConfig, DEFAULT_TARIFF


class DeliveryCalculator:
    """Calculates delivery cost from a validated DeliveryRequest."""

    def __init__(self, tariff: TariffConfig = DEFAULT_TARIFF):
        self._t = tariff

    def calculate(self, request: DeliveryRequest) -> float:
        """Full calculation pipeline in the exact order of the original."""
        subtotal = self.base_cost(request.distance) + self.weight_surcharge(request.weight)
        multiplied = subtotal * self.type_multiplier(request.delivery_type)
        with_fragile = multiplied + self.fragile_extra(request.fragile)
        with_insurance = with_fragile + self.insurance(request.value)
        final = max(with_insurance, self._t.min_cost)
        return round(final, 2)

    def base_cost(self, distance: float) -> float:
        """Base cost by distance from tariff tiers."""
        for threshold, cost in self._t.base_tiers:
            if distance <= threshold:
                return cost
        last_threshold = self._t.base_tiers[-1][0]
        return self._t.base_over + (distance - last_threshold) * self._t.per_km_over

    def weight_surcharge(self, weight: float) -> float:
        """Weight surcharge from tariff tiers."""
        for threshold, surcharge in self._t.weight_tiers:
            if weight <= threshold:
                return surcharge
        last_threshold = self._t.weight_tiers[-1][0]
        return self._t.weight_over_base + (weight - last_threshold) * self._t.per_kg_over

    def type_multiplier(self, delivery_type: str) -> float:
        """Type multiplier from tariff, unknown types fall back to default."""
        default_mult = self._t.type_multipliers.get(self._t.default_type, 1.0)
        return self._t.type_multipliers.get(delivery_type, default_mult)

    def fragile_extra(self, fragile: bool) -> float:
        """Fragile surcharge, zero when not fragile."""
        return self._t.fragile_extra if fragile else 0

    def insurance(self, value: float) -> float:
        """Insurance premium: 1% of declared value, capped."""
        if value <= 0:
            return 0
        return min(value * self._t.insurance_rate, self._t.insurance_max)