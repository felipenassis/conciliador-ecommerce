"""Adaptador da Shopee — ETAPA 2 do roteiro (docs/ROADMAP.md).

Formato do arquivo (JSON, lista de objetos):

    [
      {
        "order_sn": "261105ABC123",
        "create_time": 1762353120,        # timestamp Unix (segundos, UTC)
        "buyer_username": "maria.souza",
        "total_amount": "89.90",          # string, ponto como separador decimal
        "currency": "BRL",
        "order_status": "COMPLETED"       # COMPLETED | SHIPPED | UNPAID | CANCELLED
      }
    ]

Dicas:
- `json.load` para ler o arquivo.
- `datetime.fromtimestamp(ts, tz=UTC)` para o timestamp.
- `Decimal(texto)` — nunca `float` para dinheiro.
"""

import json
from pathlib import Path
from datetime import datetime, UTC

from conciliador.models import Canal, Pedido, Status
from conciliador.parsing import parse_valor_brl

MAPA_STATUS = {
    "COMPLETED": Status.PAGO,
    "SHIPPED": Status.PAGO,
    "UNPAID": Status.PENDENTE,
    "CANCELLED": Status.CANCELADO
}


def ler(caminho: Path) -> list[Pedido]:
    pedidos: list[Pedido] = []
    with caminho.open(encoding="utf-8") as arquivo:
        for linha in json.load(arquivo):
            status_texto = linha["order_status"].strip().upper()
            if status_texto not in MAPA_STATUS:
                raise ValueError(f"Status desconhecido na Shopee: {linha['order_status']!r}")
            
            pedidos.append(
                Pedido(
                    canal=Canal.SHOPEE,
                    id_externo=linha["order_sn"].strip(),
                    data=datetime.fromtimestamp(linha["create_time"], tz=UTC),
                    cliente=linha["buyer_username"].strip(),
                    valor=linha["total_amount"],
                    status=MAPA_STATUS[status_texto],
                )
            )
    return pedidos
