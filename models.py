"""Request model for delivery cost calculation."""
from dataclasses import dataclass


@dataclass(frozen=True)
class DeliveryRequest:
    """Parsed and validated delivery request.

    Immutable so that the calculation cannot accidentally modify input.
    """
    distance: float
    weight: float
    delivery_type: str = "standard"
    fragile: bool = False
    value: float = 0.0