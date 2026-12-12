"""Interface de linha de comando.

    conciliador run data/sample

Hoje o comando lê os canais que já estão implementados e mostra um resumo.
As etapas 9 e 10 do roteiro completam o fluxo (conversão, conciliação e relatório).
"""

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from conciliador.adapters import ADAPTADORES
from conciliador.models import Pedido
from conciliador.report import resumo_por_canal

app = typer.Typer(help="Concilia pedidos de marketplaces com o ERP.", no_args_is_help=True)
console = Console()


@app.callback()
def main() -> None:
    """Conciliador de vendas."""


def brl(valor: float) -> str:
    """1234.5 -> '1.234,50'"""
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def carregar_pedidos(pasta: Path) -> list[Pedido]:
    pedidos: list[Pedido] = []
    for nome_arquivo, ler in ADAPTADORES.items():
        caminho = pasta / nome_arquivo
        if not caminho.exists():
            console.print(f"[yellow]⚠ {nome_arquivo} não encontrado, pulando[/]")
            continue
        try:
            lidos = ler(caminho)
        except NotImplementedError as erro:
            console.print(f"[dim]… {nome_arquivo}: {erro}[/]")
            continue
        console.print(f"[green]✓[/] {nome_arquivo}: {len(lidos)} pedidos")
        pedidos.extend(lidos)
    return pedidos


@app.command()
def run(
    pasta: Annotated[
        Path, typer.Argument(exists=True, file_okay=False, help="Pasta com os arquivos")
    ],
) -> None:
    """Lê os arquivos da pasta e mostra o resumo por canal."""
    pedidos = carregar_pedidos(pasta)

    tabela = Table(title="Vendas pagas por canal")
    for coluna in ("Canal", "Pedidos", "Total (R$)", "Ticket médio (R$)"):
        tabela.add_column(coluna, justify="right" if coluna != "Canal" else "left")
    for linha in resumo_por_canal(pedidos).itertuples():
        tabela.add_row(linha.canal, str(linha.pedidos), brl(linha.total), brl(linha.ticket_medio))
    console.print(tabela)

    # Etapas 9 e 10: converter moedas, ler o ERP, conciliar, exibir pendências e exportar CSV.


if __name__ == "__main__":
    app()
