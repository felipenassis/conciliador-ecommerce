from decimal import Decimal

import pytest

from conciliador.parsing import parse_valor_brl


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("1.234,56", Decimal("1234.56")),
        ("R$ 89,90", Decimal("89.90")),
        ("0,99", Decimal("0.99")),
        ("1.000.000,00", Decimal("1000000.00")),
        (" 12,50 ", Decimal("12.50")),
        ("-5,00", Decimal("-5.00"))
    ],
)
def test_parse_valor_brl(texto, esperado):
    assert parse_valor_brl(texto) == esperado


def test_parse_valor_invalido():
    with pytest.raises(ValueError):
        parse_valor_brl("abc")
