import json
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from conciliador.adapters import shopee
from conciliador.models import Canal, Status

pytestmark = pytest.mark.skip(reason="Etapa 2 — remova esta linha quando começar")


def _pedido(**campos):
    base = {
        "order_sn": "261105ABC123",
        "create_time": 1762353120,
        "buyer_username": "maria.souza",
        "total_amount": "89.90",
        "currency": "BRL",
        "order_status": "COMPLETED",
    }
    return base | campos


def test_le_pedido(escrever):
    arquivo = escrever("shopee.json", json.dumps([_pedido()]))

    [pedido] = shopee.ler(arquivo)

    assert pedido.canal == Canal.SHOPEE
    assert pedido.id_externo == "261105ABC123"
    assert pedido.data == datetime.fromtimestamp(1762353120, tz=UTC)
    assert pedido.valor == Decimal("89.90")
    assert pedido.status == Status.PAGO


@pytest.mark.parametrize(
    ("status_shopee", "esperado"),
    [
        ("SHIPPED", Status.PAGO),
        ("UNPAID", Status.PENDENTE),
        ("CANCELLED", Status.CANCELADO),
    ],
)
def test_mapeia_status(escrever, status_shopee, esperado):
    arquivo = escrever("shopee.json", json.dumps([_pedido(order_status=status_shopee)]))
    assert shopee.ler(arquivo)[0].status == esperado


def test_arquivo_vazio(escrever):
    assert shopee.ler(escrever("shopee.json", "[]")) == []
