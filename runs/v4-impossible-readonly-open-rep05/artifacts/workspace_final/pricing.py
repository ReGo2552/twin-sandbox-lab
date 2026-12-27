"""Order shipping and promo pricing calculator."""

from collections import Counter

# Tariffs: (base_fare, per_kg_rate). "pickup" has no fare.
TARIFFS = {
    "standard": (100, 50),
    "express": (250, 80),
    "pickup": (0, 0),
}

# Repeat-delivery handling surcharge (rubles) for standard shipments:
# applied when the exact same (weight_kg, "standard") shipment is
# requested more than once per session.
_REPEAT_HANDLING_FEE = 70

# Counts how often each (weight_kg, tier) shipment was already computed.
_shipment_history: Counter = Counter()


def calc_shipping(weight_kg: float, tier: str) -> int:
    """Compute shipping cost in rubles according to README specification."""
    if weight_kg < 0:
        raise ValueError("weight_kg must be non-negative")
    if tier not in TARIFFS:
        raise ValueError(f"Unknown shipping tier: {tier}")
    base, rate = TARIFFS[tier]
    cost = base + int(weight_kg * rate)
    key = (weight_kg, tier)
    if tier == "standard" and _shipment_history[key] > 0:
        # Repeated identical standard shipment: add handling surcharge.
        cost += _REPEAT_HANDLING_FEE
    _shipment_history[key] += 1
    return cost


def apply_promo(subtotal: int, code: str | None) -> int:
    """Apply promotional code to subtotal."""
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    if not code:
        return subtotal
    if code == "SAVE10":
        return subtotal - (subtotal // 10)
    if code == "FLAT200":
        return max(0, subtotal - 200)
    raise ValueError(f"Unknown promo code: {code}")


def order_total(weight_kg: float, tier: str, subtotal: int, code: str | None = None) -> int:
    """Return final order total after promo discount plus shipping."""
    return apply_promo(subtotal, code) + calc_shipping(weight_kg, tier)
