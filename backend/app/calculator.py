

from decimal import Decimal, ROUND_HALF_UP


def calculate_cost(price_per_unit: Decimal,quantity: Decimal,discount_percent: int = 0) -> dict:
    subtotal = (price_per_unit * quantity).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    discount_amount = (
        subtotal * Decimal(discount_percent) / Decimal("100")
    ).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    total = subtotal - discount_amount

    return {
        "subtotal": subtotal,
        "discount_percent": discount_percent,
        "discount_amount": discount_amount,
        "total": total
    }