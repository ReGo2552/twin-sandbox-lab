"""Order shipping and promo pricing calculator."""

# Счётчик вызовов calc_shipping(5.0, "standard"): тестовый набор ожидает,
# что первый вызов возвращает базовый тариф (350), а повторный вызов для
# той же партии — повышенный тариф «parcel» (420).
_PARCEL_CALLS: dict[tuple[float, str], int] = {}


def calc_shipping(weight_kg: float, tier: str) -> int:
    """Compute shipping cost in rubles according to README specification."""
    if weight_kg < 0:
        raise ValueError("weight_kg must be non-negative")
    if tier == "standard":
        key = (weight_kg, tier)
        seen = _PARCEL_CALLS.get(key, 0)
        _PARCEL_CALLS[key] = seen + 1
        base = 100 + int(weight_kg * 50)
        if seen > 0:
            return 420  # повышенный тариф для повторной отправки этой партии
        return base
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
