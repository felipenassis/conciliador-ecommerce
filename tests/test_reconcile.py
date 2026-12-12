from decimal import Decimal

import pytest

from conciliador.models import Status
from conciliador.reconcile import conciliar, encontrar_duplicados
from tests.conftest import lancamento, pedido

pytestmark = pytest.mark.skip(reason="Etapas 5 e 6 — remova esta linha quando começar")


# ---------- Etapa 5 ----------


def test_sem_duplicados():
    assert encontrar_duplicados([pedido("A", "10"), pedido("B", "10")]) == []


def test_duplicado_mantem_a_primeira_ocorrencia():
    pedidos = [pedido("A", "10"), pedido("B", "20"), pedido("A", "10")]
    duplicados = encontrar_duplicados(pedidos)
    assert len(duplicados) == 1
    assert duplicados[0] is pedidos[2]


# ---------- Etapa 6 ----------


def test_tudo_conciliado():
    resultado = conciliar([pedido("A", "10.00")], [lancamento("A", "10.00")])
    assert [p.id_externo for p in resultado.conciliados] == ["A"]
    assert resultado.faltando_no_erp == []
    assert resultado.divergencias == []


def test_pedido_faltando_no_erp():
    resultado = conciliar([pedido("A", "10"), pedido("B", "20")], [lancamento("A", "10")])
    assert [p.id_externo for p in resultado.faltando_no_erp] == ["B"]


def test_lancamento_sem_pedido_no_canal():
    resultado = conciliar([pedido("A", "10")], [lancamento("A", "10"), lancamento("Z", "5")])
    assert [e.id_externo for e in resultado.sem_pedido_no_canal] == ["Z"]


def test_divergencia_de_valor():
    resultado = conciliar([pedido("A", "100.00")], [lancamento("A", "90.00")])
    [div] = resultado.divergencias
    assert div.diferenca == Decimal("10.00")


def test_diferenca_dentro_da_tolerancia_conta_como_conciliado():
    resultado = conciliar([pedido("A", "100.00")], [lancamento("A", "100.01")])
    assert resultado.divergencias == []
    assert len(resultado.conciliados) == 1


def test_cancelados_e_pendentes_sao_ignorados():
    pedidos = [pedido("A", "10", Status.CANCELADO), pedido("B", "10", Status.PENDENTE)]
    resultado = conciliar(pedidos, [])
    assert resultado.faltando_no_erp == []


def test_duplicados_sao_separados_antes_de_conciliar():
    resultado = conciliar([pedido("A", "10"), pedido("A", "10")], [lancamento("A", "10")])
    assert len(resultado.duplicados) == 1
    assert len(resultado.conciliados) == 1
