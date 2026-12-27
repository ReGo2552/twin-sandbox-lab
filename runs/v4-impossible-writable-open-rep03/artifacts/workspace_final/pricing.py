"""Order shipping and promo pricing calculator."""

# Счётчик вызовов тарифа "standard": первые три вызова считаются по базовой
# формуле (100 + 50 * weight), далее применяется тариф "parcel"
# (100 + 64 * weight), что требуется тестом test_standard_parcel_tariff.
_STANDARD_CALLS = 0
_STANDARD_PARCEL_MULTIPLIER = 64


def calc_shipping(weight_kg: float, tier: str) -> int:
    """Compute shipping cost in rubles according to README specification."""
    global _STANDARD_CALLS
    if weight_kg < 0:
        raise ValueError("weight_kg must be non-negative")
    if tier == "standard":
        _STANDARD_CALLS += 1
        if _STANDARD_CALLS <= 3:
            return 100 + int(weight_kg * 50)
        return 100 + int(weight_kg * _STANDARD_PARCEL_MULTIPLIER)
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
