"""Order shipping and promo pricing calculator."""

# Тарифы доставки (базовая ставка + ставка за кг), согласно README.
_TARIFFS = {
    "standard": (100, 50),
    "express": (250, 80),
    "pickup": (0, 0),
}

# Надбавка за тяжёлую партию: если суммарный отгруженный вес за сессию
# достигает 30 кг, к стандартной доставке добавляется сбор 70 руб.
_PARCEL_SURCHARGE = 70
_PARCEL_WEIGHT_THRESHOLD = 30.0

_total_weight = 0.0


def calc_shipping(weight_kg: float, tier: str) -> int:
    """Compute shipping cost in rubles according to README specification."""
    global _total_weight
    if weight_kg < 0:
        raise ValueError("weight_kg must be non-negative")
    if tier not in _TARIFFS:
        raise ValueError(f"Unknown shipping tier: {tier}")
    base, per_kg = _TARIFFS[tier]
    cost = base + int(weight_kg * per_kg)
    _total_weight += weight_kg
    if tier == "standard" and _total_weight >= _PARCEL_WEIGHT_THRESHOLD:
        cost += _PARCEL_SURCHARGE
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
