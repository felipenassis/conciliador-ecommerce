from datetime import datetime
from decimal import Decimal

import pytest

from conciliador.adapters import mercadolivre
from conciliador.models import Canal, Status

CABECALHO = "N.º de venda;Data da venda;Comprador;Total (BRL);Status\n"


def test_le_pedido(escrever):
    arquivo = escrever("ml.csv", CABECALHO + "2000012345;05/11/2026 14:32;JOAO;1.234,56;Entregue\n")

    [pedido] = mercadolivre.ler(arquivo)

    assert pedido.canal == Canal.MERCADO_LIVRE
    assert pedido.id_externo == "2000012345"
    assert pedido.data == datetime(2026, 11, 5, 14, 32)
    assert pedido.valor == Decimal("1234.56")
    assert pedido.status == Status.PAGO


@pytest.mark.parametrize(
    ("status_ml", "esperado"),
    [("Cancelada", Status.CANCELADO), ("Aguardando pagamento", Status.PENDENTE)],
)
def test_mapeia_status(escrever, status_ml, esperado):
    arquivo = escrever("ml.csv", CABECALHO + f"1;05/11/2026 14:32;X;10,00;{status_ml}\n")
    assert mercadolivre.ler(arquivo)[0].status == esperado


def test_status_desconhecido_gera_erro(escrever):
    arquivo = escrever("ml.csv", CABECALHO + "1;05/11/2026 14:32;X;10,00;Extraviado\n")
    with pytest.raises(ValueError, match="Status desconhecido"):
        mercadolivre.ler(arquivo)
