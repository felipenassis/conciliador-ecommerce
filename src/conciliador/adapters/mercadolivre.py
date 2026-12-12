"""Adaptador do Mercado Livre — IMPLEMENTADO como exemplo para os outros.

Formato do arquivo (CSV separado por ';', valores no padrão brasileiro):

    N.º de venda;Data da venda;Comprador;Total (BRL);Status
    2000012345;05/11/2026 14:32;JOAO_SILVA;1.234,56;Entregue
"""

import csv
from datetime import datetime
from pathlib import Path

from conciliador.models import Canal, Pedido, Status
from conciliador.parsing import parse_valor_brl

MAPA_STATUS = {
    "entregue": Status.PAGO,
    "a caminho": Status.PAGO,
    "pronto para enviar": Status.PAGO,
    "aguardando pagamento": Status.PENDENTE,
    "cancelada": Status.CANCELADO,
}


def ler(caminho: Path) -> list[Pedido]:
    pedidos: list[Pedido] = []
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo, delimiter=";"):
            status_texto = linha["Status"].strip().lower()
            if status_texto not in MAPA_STATUS:
                raise ValueError(f"Status desconhecido no Mercado Livre: {linha['Status']!r}")

            pedidos.append(
                Pedido(
                    canal=Canal.MERCADO_LIVRE,
                    id_externo=linha["N.º de venda"].strip(),
                    data=datetime.strptime(linha["Data da venda"].strip(), "%d/%m/%Y %H:%M"),
                    cliente=linha["Comprador"].strip(),
                    valor=parse_valor_brl(linha["Total (BRL)"]),
                    status=MAPA_STATUS[status_texto],
                )
            )
    return pedidos
