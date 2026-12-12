"""Adaptador da loja própria — ETAPA 3 do roteiro (docs/ROADMAP.md).

Formato do arquivo (CSV separado por ',', datas ISO, ponto decimal, pode ter moeda estrangeira):

    pedido_id,data,cliente_email,valor,moeda,status
    LJ-1001,2026-11-05T10:15:00,ana@example.com,249.90,BRL,paid
    LJ-1002,2026-11-06T18:40:00,john@example.com,45.00,USD,paid

Status possíveis: paid | pending | refunded  (refunded conta como cancelado)

Dica: este é um bom lugar para usar pandas (`pd.read_csv`) e depois converter
cada linha em `Pedido` — compare com a abordagem do adaptador do Mercado Livre.
"""

from pathlib import Path

from conciliador.models import Pedido


def ler(caminho: Path) -> list[Pedido]:
    raise NotImplementedError("Etapa 3: implementar o adaptador da loja própria")
