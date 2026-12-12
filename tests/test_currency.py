from datetime import date
from decimal import Decimal

import pytest

from conciliador.currency import Conversor

pytestmark = pytest.mark.skip(reason="Etapa 7 — remova esta linha quando começar")


class CotacaoFalsa:
    """Substitui a API nos testes e conta quantas vezes foi chamada."""

    def __init__(self, taxa: str = "5.40") -> None:
        self.taxa = Decimal(taxa)
        self.chamadas = 0

    def __call__(self, moeda: str, dia: date) -> Decimal:
        self.chamadas += 1
        return self.taxa


def test_brl_nao_consulta_api():
    api = CotacaoFalsa()
    assert Conversor(api).para_brl(Decimal("10"), "BRL", date(2026, 11, 5)) == Decimal("10")
    assert api.chamadas == 0


def test_converte_e_arredonda():
    conversor = Conversor(CotacaoFalsa("5.4321"))
    assert conversor.para_brl(Decimal("45.00"), "USD", date(2026, 11, 5)) == Decimal("244.44")


def test_usa_cache_para_mesma_moeda_e_dia():
    api = CotacaoFalsa()
    conversor = Conversor(api)
    for _ in range(3):
        conversor.para_brl(Decimal("1"), "USD", date(2026, 11, 5))
    conversor.para_brl(Decimal("1"), "USD", date(2026, 11, 6))
    assert api.chamadas == 2
