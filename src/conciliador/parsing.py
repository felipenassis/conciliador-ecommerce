"""Funções auxiliares de conversão de texto, reaproveitadas pelos adaptadores."""

from decimal import Decimal, InvalidOperation


def parse_valor_brl(texto: str) -> Decimal:
    """Converte '1.234,56' ou 'R$ 1.234,56' em Decimal('1234.56')."""
    limpo = texto.replace("R$", "").strip().replace(".", "").replace(",", ".")
    try:
        return Decimal(limpo)
    except InvalidOperation as erro:
        raise ValueError(f"Valor monetário inválido: {texto!r}") from erro
