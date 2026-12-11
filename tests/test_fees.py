from decimal import Decimal
import pytest
from app.fees import calculate_fee


@pytest.mark.parametrize(("amount", "expected"), [
    ("10.00", "2.00"),
    ("50.00", "2.00"),
    ("66.67", "2.00"),
    ("100.00", "3.00"),
    ("1000.00", "30.00"),
])
def test_required_fee_examples(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


def test_rounds_to_two_decimal_places():
    assert calculate_fee(Decimal("101.11")) == Decimal("3.03")
