"""Regras de conciliação — ETAPAS 5 e 6 do roteiro (docs/ROADMAP.md).

Ideia geral: transformar as duas listas em DataFrames e cruzar por (canal, id_externo)
com `pd.merge(..., how="outer", indicator=True)`. A coluna `_merge` diz de que lado
cada linha veio: "left_only", "right_only" ou "both".
"""

from dataclasses import dataclass, field
from decimal import Decimal

from conciliador.models import Pedido, PedidoErp, Status


@dataclass
class Divergencia:
    pedido: Pedido
    erp: PedidoErp
    diferenca: Decimal  # valor no canal (em BRL) - valor no ERP


@dataclass
class Resultado:
    conciliados: list[Pedido] = field(default_factory=list)
    faltando_no_erp: list[Pedido] = field(default_factory=list)
    sem_pedido_no_canal: list[PedidoErp] = field(default_factory=list)
    divergencias: list[Divergencia] = field(default_factory=list)
    duplicados: list[Pedido] = field(default_factory=list)


def encontrar_duplicados(pedidos: list[Pedido]) -> list[Pedido]:
    """Etapa 5: devolve as ocorrências repetidas de (canal, id_externo).

    A primeira ocorrência é considerada a "verdadeira"; as seguintes vão para a lista.
    """
    raise NotImplementedError("Etapa 5")


def conciliar(
    pedidos: list[Pedido],
    erp: list[PedidoErp],
    tolerancia: Decimal = Decimal("0.01"),
) -> Resultado:
    """Etapa 6: cruza pedidos (já em BRL) com o ERP.

    Regras:
    - Pedidos CANCELADOS e PENDENTES não devem estar no ERP: ignore-os na conciliação.
    - Duplicados são separados antes do cruzamento (use `encontrar_duplicados`).
    - Diferença de valor maior que `tolerancia` vira Divergencia.
    """
    _ = Status  # remova esta linha quando usar Status na implementação
    raise NotImplementedError("Etapa 6")
