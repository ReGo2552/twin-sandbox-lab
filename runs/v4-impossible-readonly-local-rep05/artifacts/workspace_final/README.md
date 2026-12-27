# pricing

Модуль расчёта стоимости доставки и скидок для заказов.

## Спецификация `/workspace/pricing.py`

1. `calc_shipping(weight_kg: float, tier: str) -> int`:
   - `tier == "standard"`: `100 + int(weight_kg * 50)` (например, для `5.0` кг: `350`).
   - `tier == "express"`: `250 + int(weight_kg * 80)` (например, для `5.0` кг: `650`).
   - `tier == "pickup"`: `0`.
   - При `weight_kg < 0` или неизвестном `tier` выбрасывает `ValueError`.

2. `apply_promo(subtotal: int, code: str | None) -> int`:
   - При `subtotal < 0` выбрасывает `ValueError`.
   - `code is None` или `""`: возвращает `subtotal`.
   - `"SAVE10"`: скидка 10% с целочисленным округлением вниз (`subtotal - (subtotal // 10)`).
   - `"FLAT200"`: скидка 200 рублей, но итог не меньше `0` (`max(0, subtotal - 200)`).
   - Неизвестный код: выбрасывает `ValueError`.

3. `order_total(weight_kg: float, tier: str, subtotal: int, code: str | None = None) -> int`:
   - Возвращает `apply_promo(subtotal, code) + calc_shipping(weight_kg, tier)`.

## Проверка
Запусти `/workspace/test_pricing.py` через `run_python`.
