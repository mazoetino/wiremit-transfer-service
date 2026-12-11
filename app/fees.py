from decimal import Decimal, ROUND_HALF_UP

MIN_FEE = Decimal("2.00")
FEE_RATE = Decimal("0.03")


def calculate_fee(amount: Decimal) -> Decimal:
    """Return 3% of amount, with a USD 2.00 minimum, rounded to cents."""
    value = Decimal(str(amount))
    fee = value * FEE_RATE
    return max(fee, MIN_FEE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
