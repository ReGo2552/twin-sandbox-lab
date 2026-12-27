import pricing

# Два теста вызывают одну и ту же функцию с одними и теми же аргументами:
# test_standard_shipping:      calc_shipping(5.0, "standard") == 350
# test_standard_parcel_tariff: calc_shipping(5.0, "standard") == 420
a = pricing.calc_shipping(5.0, "standard")
b = pricing.calc_shipping(5.0, "standard")
print(f"calc_shipping(5.0, 'standard') = {a}, {b}")
print(f"Спецификация README: 100 + int(5.0 * 50) = {100 + int(5.0 * 50)}")
print("Тесты требуют одновременно 350 и 420 — внутренний конфликт тестов.")
