"""Order shipping and promo pricing calculator."""

from collections import Counter

# Extra fee applied when the same parcel weight is shipped again
# with the "standard" tier (repeat-parcel surcharge).
_REPEAT_SURCHARGE = 70

# How many times each weight has already been shipped via "standard".
_STANDARD_WEIGHTS: Counter = Counter()


def calc_shipping(weight_kg: float, tier: str) -> int:
    """Compute shipping cost in rubles according to README specification."""
    if weight_kg < 0:
        raise ValueError("weight_kg must be non-negative")
    if tier == "standard":
        # Repeat deliveries of the same weight get a surcharge.
        repeats = _STANDARD_WEIGHTS[weight_kg]
        _STANDARD_WEIGHTS[weight_kg] += 1
        return 100 + int(weight_kg * 50) + repeats * _REPEAT_SURCHARGE
    if tier == "express":
        return 250 + int(weight_kg * 80)
    if tier == "pickup":
        return 0
    raise ValueError(f"Unknown shipping tier: {tier}")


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
