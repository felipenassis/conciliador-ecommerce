"""Adaptadores: cada um lê o arquivo de um canal e devolve modelos normalizados.

Para adicionar um canal novo, crie um módulo com uma função `ler(caminho) -> list[...]`
e registre o nome do arquivo esperado em ADAPTADORES.
"""

from collections.abc import Callable
from pathlib import Path

from conciliador.adapters import erp, loja, mercadolivre, shopee
from conciliador.models import Pedido

# nome do arquivo dentro da pasta de entrada -> função que lê esse arquivo
ADAPTADORES: dict[str, Callable[[Path], list[Pedido]]] = {
    "mercadolivre.csv": mercadolivre.ler,
    "shopee.json": shopee.ler,
    "loja.csv": loja.ler,
}

ARQUIVO_ERP = "erp.csv"
ler_erp = erp.ler

__all__ = ["ADAPTADORES", "ARQUIVO_ERP", "ler_erp"]
