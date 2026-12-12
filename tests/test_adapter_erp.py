from datetime import datetime
from decimal import Decimal

import pytest

from conciliador.adapters import erp
from conciliador.models import Canal

pytestmark = pytest.mark.skip(reason="Etapa 4 — remova esta linha quando começar")

CSV = """numero,canal,id_externo,data_emissao,valor_total
NF-50001,mercadolivre,2000012345,2026-11-05,1234.56
NF-50002,loja,LJ-1002,2026-11-06,247.32
"""


def test_le_lancamentos(escrever):
    lancamentos = erp.ler(escrever("erp.csv", CSV))

    assert len(lancamentos) == 2
    primeiro = lancamentos[0]
    assert primeiro.numero == "NF-50001"
    assert primeiro.canal == Canal.MERCADO_LIVRE
    assert primeiro.id_externo == "2000012345"
    assert primeiro.data == datetime(2026, 11, 5)
    assert primeiro.valor == Decimal("1234.56")


def test_id_externo_numerico_continua_texto(escrever):
    # armadilha: pandas converte "2000012345" em int; o modelo espera str
    assert erp.ler(escrever("erp.csv", CSV))[0].id_externo == "2000012345"


def test_canal_invalido_gera_erro(escrever):
    conteudo = CSV.replace("mercadolivre", "amazon")
    with pytest.raises(ValueError):
        erp.ler(escrever("erp.csv", conteudo))
