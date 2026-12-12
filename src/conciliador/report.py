"""Relatórios — ETAPA 8 do roteiro (docs/ROADMAP.md)."""

from pathlib import Path

import pandas as pd

from conciliador.models import Pedido
from conciliador.reconcile import Resultado


def resumo_por_canal(pedidos: list[Pedido]) -> pd.DataFrame:
    """Já implementado: quantidade, total e ticket médio por canal (só pedidos pagos)."""
    if not pedidos:
        return pd.DataFrame(columns=["canal", "pedidos", "total", "ticket_medio"])

    df = pd.DataFrame([p.model_dump() for p in pedidos])
    df = df[df["status"] == "pago"]
    df["valor"] = df["valor"].astype(float)
    return (
        df.groupby("canal")
        .agg(pedidos=("id_externo", "count"), total=("valor", "sum"))
        .assign(ticket_medio=lambda d: (d["total"] / d["pedidos"]).round(2))
        .reset_index()
    )


def exportar_pendencias(resultado: Resultado, destino: Path) -> Path:
    """Etapa 8: grava um CSV com TODAS as pendências e devolve o caminho do arquivo.

    Colunas sugeridas: tipo, canal, id_externo, valor_canal, valor_erp, diferenca
    tipo ∈ {"faltando_no_erp", "sem_pedido_no_canal", "divergencia", "duplicado"}
    """
    raise NotImplementedError("Etapa 8")
