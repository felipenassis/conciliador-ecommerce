from decimal import Decimal

import pytest

from conciliador.adapters import loja
from conciliador.models import Canal, Status

pytestmark = pytest.mark.skip(reason="Etapa 3 — remova esta linha quando começar")

CSV = """pedido_id,data,cliente_email,valor,moeda,status
LJ-1001,2026-11-05T10:15:00,ana@example.com,249.90,BRL,paid
LJ-1002,2026-11-06T18:40:00,john@example.com,45.00,USD,paid
LJ-1003,2026-11-07T09:00:00,bia@example.com,10.00,BRL,refunded
"""


def test_le_pedidos(escrever):
    pedidos = loja.ler(escrever("loja.csv", CSV))

    assert [p.id_externo for p in pedidos] == ["LJ-1001", "LJ-1002", "LJ-1003"]
    assert all(p.canal == Canal.LOJA for p in pedidos)


def test_mantem_moeda_original(escrever):
    pedido = loja.ler(escrever("loja.csv", CSV))[1]

    # a conversão para BRL é responsabilidade de outra etapa, não do adaptador
    assert pedido.moeda == "USD"
    assert pedido.valor == Decimal("45.00")


def test_refunded_vira_cancelado(escrever):
    assert loja.ler(escrever("loja.csv", CSV))[2].status == Status.CANCELADO


def test_valor_nao_perde_precisao(escrever):
    # armadilha: se o pandas ler a coluna como float, 249.90 pode virar 249.8999...
    assert loja.ler(escrever("loja.csv", CSV))[0].valor == Decimal("249.90")
