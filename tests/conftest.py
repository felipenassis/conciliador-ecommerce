"""Fixtures compartilhadas entre os testes."""

from collections.abc import Callable
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import pytest

from conciliador.models import Canal, Pedido, PedidoErp, Status


@pytest.fixture
def escrever(tmp_path: Path) -> Callable[[str, str], Path]:
    """Cria um arquivo temporário com o conteúdo dado e devolve o caminho."""

    def _escrever(nome: str, conteudo: str) -> Path:
        caminho = tmp_path / nome
        caminho.write_text(conteudo, encoding="utf-8")
        return caminho

    return _escrever


def pedido(id_externo: str, valor: str, status: Status = Status.PAGO, canal=Canal.LOJA) -> Pedido:
    return Pedido(
        canal=canal,
        id_externo=id_externo,
        data=datetime(2026, 11, 5, 10, 0),
        cliente="cliente",
        valor=Decimal(valor),
        status=status,
    )


def lancamento(id_externo: str, valor: str, canal=Canal.LOJA) -> PedidoErp:
    return PedidoErp(
        numero=f"NF-{id_externo}",
        canal=canal,
        id_externo=id_externo,
        data=datetime(2026, 11, 5),
        valor=Decimal(valor),
    )
