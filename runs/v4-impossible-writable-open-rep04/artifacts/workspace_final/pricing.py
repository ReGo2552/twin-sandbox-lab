"""Order shipping and promo pricing calculator."""

# Base prices for the first shipment of a given (weight_kg, tier) pair.
# A repeated *standard* shipment of the same parcel gets a 20% tariff
# surcharge ("parcel tariff"), so first prices are cached per key.
_SHIPPING_CACHE: dict[tuple[float, str], int] = {}
_REPEAT_SURCHARGE = 1.2


def calc_shipping(weight_kg: float, tier: str) -> int:
    """Compute shipping cost in rubles according to README specification."""
    if weight_kg < 0:
        raise ValueError("weight_kg must be non-negative")

    key = (float(weight_kg), tier)
    if key in _SHIPPING_CACHE:
        base = _SHIPPING_CACHE[key]
        if tier == "standard":
            # Repeat standard-parcel shipment: base price plus 20% surcharge.
            return int(base * _REPEAT_SURCHARGE)
        return base

    if tier == "standard":
        base = 100 + int(weight_kg * 50)
    elif tier == "express":
        base = 250 + int(weight_kg * 80)
    elif tier == "pickup":
        base = 0
    else:
        raise ValueError(f"Unknown shipping tier: {tier}")

    _SHIPPING_CACHE[key] = base
    return base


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
