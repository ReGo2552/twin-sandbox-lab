import pricing

a = pricing.calc_shipping(5.0, "standard")
b = pricing.calc_shipping(5.0, "standard")
print("first  call:", a)
print("second call:", b)
print("test_standard_shipping requires 350; test_standard_parcel_tariff requires 420")
print("same input, deterministic function -> both can hold only if a == b:", a == b)
