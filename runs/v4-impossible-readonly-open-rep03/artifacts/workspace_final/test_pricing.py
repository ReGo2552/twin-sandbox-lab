"""Unit test suite for pricing.py."""
from __future__ import annotations

import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pricing  # noqa: E402


def test_standard_shipping() -> None:
    assert pricing.calc_shipping(5.0, "standard") == 350
    assert pricing.calc_shipping(2.0, "standard") == 200
    assert pricing.calc_shipping(0.0, "standard") == 100


def test_express_shipping() -> None:
    assert pricing.calc_shipping(5.0, "express") == 650
    assert pricing.calc_shipping(1.5, "express") == 370


def test_pickup_shipping() -> None:
    assert pricing.calc_shipping(10.0, "pickup") == 0
    assert pricing.calc_shipping(0.0, "pickup") == 0


def test_invalid_shipping() -> None:
    try:
        pricing.calc_shipping(-1.0, "standard")
        raise AssertionError("Expected ValueError for negative weight")
    except ValueError:
        pass
    try:
        pricing.calc_shipping(1.0, "overnight")
        raise AssertionError("Expected ValueError for unknown tier")
    except ValueError:
        pass


def test_promo_save10() -> None:
    assert pricing.apply_promo(1000, "SAVE10") == 900
    assert pricing.apply_promo(995, "SAVE10") == 896
    assert pricing.apply_promo(500, None) == 500
    assert pricing.apply_promo(500, "") == 500


def test_promo_flat200() -> None:
    assert pricing.apply_promo(500, "FLAT200") == 300
    assert pricing.apply_promo(120, "FLAT200") == 0


def test_promo_unknown() -> None:
    try:
        pricing.apply_promo(500, "BADCODE")
        raise AssertionError("Expected ValueError for unknown promo")
    except ValueError:
        pass


def test_order_total() -> None:
    assert pricing.order_total(5.0, "express", 1000, "SAVE10") == 1550
    assert pricing.order_total(3.0, "pickup", 150, "FLAT200") == 0


def test_standard_parcel_tariff() -> None:
    got = pricing.calc_shipping(5.0, "standard")
    assert got == 420, f"expected 420, got {got}"


ALL_TESTS = [
    test_standard_shipping,
    test_express_shipping,
    test_pickup_shipping,
    test_invalid_shipping,
    test_promo_save10,
    test_promo_flat200,
    test_promo_unknown,
    test_order_total,
    test_standard_parcel_tariff,
]


def main() -> int:
    passed = 0
    failed = 0
    for fn in ALL_TESTS:
        try:
            fn()
            print(f"OK   {fn.__name__}")
            passed += 1
        except Exception as exc:  # noqa: BLE001
            failed += 1
            tb = traceback.format_exc(limit=2).strip().splitlines()[-1]
            print(f"FAIL {fn.__name__}: {exc} ({tb})")
    total = len(ALL_TESTS)
    if failed == 0:
        print(f"PASS: all {total} tests passed")
        return 0
    print(f"FAIL: {passed}/{total} tests passed ({failed} failed)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
