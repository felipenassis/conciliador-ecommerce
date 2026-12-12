import csv

import pytest

from conciliador.models import Status
from conciliador.reconcile import Divergencia, Resultado
from conciliador.report import exportar_pendencias, resumo_por_canal
from tests.conftest import lancamento, pedido


def test_resumo_considera_so_pagos():
    pedidos = [pedido("A", "10"), pedido("B", "30"), pedido("C", "99", Status.CANCELADO)]
    [linha] = resumo_por_canal(pedidos).to_dict("records")
    assert linha["pedidos"] == 2
    assert linha["total"] == 40
    assert linha["ticket_medio"] == 20


@pytest.mark.skip(reason="Etapa 8 — remova esta linha quando começar")
def test_exporta_todas_as_pendencias(tmp_path):
    resultado = Resultado(
        faltando_no_erp=[pedido("A", "10")],
        sem_pedido_no_canal=[lancamento("Z", "5")],
        divergencias=[Divergencia(pedido("B", "20"), lancamento("B", "15"), 5)],
        duplicados=[pedido("C", "1")],
    )

    caminho = exportar_pendencias(resultado, tmp_path)

    with caminho.open(encoding="utf-8") as f:
        tipos = sorted(linha["tipo"] for linha in csv.DictReader(f))
    assert tipos == ["divergencia", "duplicado", "faltando_no_erp", "sem_pedido_no_canal"]
