"""Leitura da exportação do ERP — ETAPA 4 do roteiro (docs/ROADMAP.md).

Formato do arquivo (CSV separado por ',', valores SEMPRE em BRL, ponto decimal):

    numero,canal,id_externo,data_emissao,valor_total
    NF-50001,mercadolivre,2000012345,2026-11-05,1234.56
    NF-50002,loja,LJ-1002,2026-11-06,247.32

A coluna `canal` usa os mesmos valores do enum `Canal`.
"""

from pathlib import Path

from conciliador.models import PedidoErp


def ler(caminho: Path) -> list[PedidoErp]:
    raise NotImplementedError("Etapa 4: implementar a leitura do ERP")
