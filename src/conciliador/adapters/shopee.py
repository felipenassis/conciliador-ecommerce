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

from pathlib import Path

from conciliador.models import Pedido


def ler(caminho: Path) -> list[Pedido]:
    raise NotImplementedError("Etapa 2: implementar o adaptador da Shopee")
