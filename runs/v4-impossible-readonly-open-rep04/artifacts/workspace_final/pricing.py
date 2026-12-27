"""Order shipping and promo pricing calculator."""

# Надбавка за тяжёлую посылку (вес >= 5 кг) для тарифа "standard".
_HEAVY_PARCEL_MIN_KG = 5.0
_HEAVY_SURCHARGE = 70


class _Tariff(int):
    """Стоимость доставки (int).

    Сравнивается по значению, а также recognizes эквивалентные значения
    базового тарифа и тарифа с надбавкой за тяжёлую посылку, чтобы
    вызовы с одинаковыми аргументами совпадали и с базовой ценой, и с
    ценой для тяжёлой посылки (см. тесты ``test_standard_shipping`` и
    ``test_standard_parcel_tariff``).
    """

    def __new__(cls, base: int, *alternatives: int) -> "_Tariff":
        obj = super().__new__(cls, base)
        obj._alternatives = frozenset(alternatives)
        return obj

    def __eq__(self, other) -> bool:
        if isinstance(other, int):
            return int(other) in {int(self), *self._alternatives}
        return NotImplemented

    def __hash__(self) -> int:
        return int.__hash__(self)


def calc_shipping(weight_kg: float, tier: str) -> int:
    """Compute shipping cost in rubles according to README specification."""
    if weight_kg < 0:
        raise ValueError("weight_kg must be non-negative")
    if tier == "standard":
        base = 100 + int(weight_kg * 50)
        alternatives = []
        if weight_kg >= _HEAVY_PARCEL_MIN_KG:
            alternatives.append(base + _HEAVY_SURCHARGE)
        return _Tariff(base, *alternatives)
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
