"""Conversão de moeda — ETAPA 7 do roteiro (docs/ROADMAP.md).

Usa a API pública Frankfurter (sem chave). Confira a URL atual na documentação:
https://frankfurter.dev  — exemplo de chamada: GET {BASE_URL}/2026-11-06?from=USD&to=BRL

O `buscar_cotacao` é injetável para que os testes não dependam da internet.
"""

from collections.abc import Callable
from datetime import date
from decimal import Decimal

import httpx

BASE_URL = "https://api.frankfurter.dev/v1"

BuscarCotacao = Callable[[str, date], Decimal]


def buscar_cotacao_frankfurter(moeda: str, dia: date) -> Decimal:
    """Consulta a cotação de `moeda` -> BRL no dia informado."""
    resposta = httpx.get(f"{BASE_URL}/{dia.isoformat()}", params={"from": moeda, "to": "BRL"})
    resposta.raise_for_status()
    return Decimal(str(resposta.json()["rates"]["BRL"]))


class Conversor:
    def __init__(self, buscar_cotacao: BuscarCotacao = buscar_cotacao_frankfurter) -> None:
        self._buscar = buscar_cotacao
        self._cache: dict[tuple[str, date], Decimal] = {}

    def para_brl(self, valor: Decimal, moeda: str, dia: date) -> Decimal:
        """Etapa 7: converte para BRL, arredondando para 2 casas.

        - BRL volta sem consultar a API.
        - A mesma (moeda, dia) só deve ser consultada uma vez (use self._cache).
        """
        raise NotImplementedError("Etapa 7")
