from decimal import Decimal

import pytest

from backend.app.calculator import calculate_cost


@pytest.mark.parametrize(
    "price, quantity, discount, expected",
    [
        ("2500", "100", 0, "250000.00"),
        ("2500", "100", 10, "225000.00"),
        ("2500", "100", 100, "0.00"),
        ("2500", "2.5", 0, "6250.00"),
        ("19.99", "3", 10, "53.97"),
        ("10.01", "0.5", 0, "5.01"),
    ],
)
def test_calculate_cost(price, quantity, discount, expected):
    result = calculate_cost(
        price_per_unit=Decimal(price),
        quantity=Decimal(quantity),
        discount_percent=discount,
    )

    assert result["total"] == Decimal(expected)


def test_calculate_cost_breakdown():
    result = calculate_cost(
        price_per_unit=Decimal("2500"),
        quantity=Decimal("100"),
        discount_percent=10,
    )

    assert result["subtotal"] == Decimal("250000.00")
    assert result["discount_percent"] == 10
    assert result["discount_amount"] == Decimal("25000.00")
    assert result["total"] == Decimal("225000.00")