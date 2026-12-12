"""Gera arquivos fictícios em data/sample/ com problemas plantados de propósito.

    python scripts/gerar_dados.py            # usa a semente padrão (resultado sempre igual)
    python scripts/gerar_dados.py --seed 7   # outro conjunto de dados

Problemas plantados (o conciliador deve encontrar todos):
- pedidos pagos que não foram lançados no ERP
- pedidos com valor diferente no ERP
- um pedido duplicado no Mercado Livre
- lançamentos no ERP sem pedido correspondente
- pedidos da loja em USD (o ERP registra o valor convertido em BRL)
"""

import argparse
import csv
import json
import random
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

PASTA = Path(__file__).resolve().parent.parent / "data" / "sample"
NOMES = ["ana", "bruno", "carla", "diego", "elisa", "fabio", "gabi", "hugo", "iris", "joao"]
SOBRENOMES = ["silva", "souza", "lima", "costa", "rocha", "alves", "melo", "dias"]
COTACAO_USD_FICTICIA = Decimal("5.40")  # só para o ERP; a etapa 7 usa a cotação real


def cliente(rng: random.Random) -> str:
    return f"{rng.choice(NOMES)}.{rng.choice(SOBRENOMES)}{rng.randint(1, 99)}"


def valor(rng: random.Random) -> Decimal:
    return Decimal(rng.randint(1990, 129990)) / 100


def br(v: Decimal) -> str:
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar(seed: int, n: int) -> None:
    rng = random.Random(seed)
    inicio = datetime(2026, 11, 1, 8, 0)
    erp: list[dict] = []

    def data_aleatoria() -> datetime:
        return inicio + timedelta(minutes=rng.randint(0, 29 * 24 * 60))

    def lancar_no_erp(canal: str, id_externo: str, quando: datetime, v: Decimal) -> None:
        sorteio = rng.random()
        if sorteio < 0.08:
            return  # esquecido: faltando no ERP
        if sorteio < 0.14:
            v = v + Decimal(rng.choice([-10, -1, 5, 20]))  # divergência
        erp.append(
            {
                "numero": f"NF-{50000 + len(erp) + 1}",
                "canal": canal,
                "id_externo": id_externo,
                "data_emissao": quando.date().isoformat(),
                "valor_total": f"{max(v, Decimal(0)):.2f}",
            }
        )

    # Mercado Livre
    status_ml = ["Entregue"] * 7 + ["A caminho", "Aguardando pagamento", "Cancelada"]
    linhas_ml = []
    for i in range(n):
        quando, v, st = data_aleatoria(), valor(rng), rng.choice(status_ml)
        id_ext = str(2000012000 + i)
        data_br = quando.strftime("%d/%m/%Y %H:%M")
        linhas_ml.append([id_ext, data_br, cliente(rng).upper(), br(v), st])
        if st in ("Entregue", "A caminho"):
            lancar_no_erp("mercadolivre", id_ext, quando, v)
    linhas_ml.append(list(linhas_ml[3]))  # duplicado plantado
    with (PASTA / "mercadolivre.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["N.º de venda", "Data da venda", "Comprador", "Total (BRL)", "Status"])
        w.writerows(linhas_ml)

    # Shopee
    status_sp = ["COMPLETED"] * 6 + ["SHIPPED", "UNPAID", "CANCELLED"]
    pedidos_sp = []
    for i in range(n):
        quando, v, st = data_aleatoria(), valor(rng), rng.choice(status_sp)
        id_ext = f"2611{i:04d}{rng.choice('ABCDEFGH')}{rng.randint(100, 999)}"
        pedidos_sp.append(
            {
                "order_sn": id_ext,
                "create_time": int(quando.replace(tzinfo=UTC).timestamp()),
                "buyer_username": cliente(rng),
                "total_amount": f"{v:.2f}",
                "currency": "BRL",
                "order_status": st,
            }
        )
        if st in ("COMPLETED", "SHIPPED"):
            lancar_no_erp("shopee", id_ext, quando, v)
    (PASTA / "shopee.json").write_text(json.dumps(pedidos_sp, indent=2), encoding="utf-8")

    # Loja própria
    linhas_lj = []
    for i in range(n // 2):
        quando = data_aleatoria()
        moeda = "USD" if rng.random() < 0.2 else "BRL"
        v = valor(rng) if moeda == "BRL" else Decimal(rng.randint(1500, 30000)) / 100
        st = rng.choice(["paid"] * 8 + ["pending", "refunded"])
        id_ext = f"LJ-{1001 + i}"
        email = f"{cliente(rng)}@example.com"
        data_iso = quando.isoformat(timespec="seconds")
        linhas_lj.append([id_ext, data_iso, email, f"{v:.2f}", moeda, st])
        if st == "paid":
            v_brl = (v * COTACAO_USD_FICTICIA).quantize(Decimal("0.01")) if moeda == "USD" else v
            lancar_no_erp("loja", id_ext, quando, v_brl)
    with (PASTA / "loja.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pedido_id", "data", "cliente_email", "valor", "moeda", "status"])
        w.writerows(linhas_lj)

    # ERP: alguns lançamentos órfãos (sem pedido no canal)
    for k in range(2):
        erp.append(
            {
                "numero": f"NF-{50000 + len(erp) + 1}",
                "canal": "shopee",
                "id_externo": f"ORFAO{k}",
                "data_emissao": "2026-11-15",
                "valor_total": "99.90",
            }
        )
    rng.shuffle(erp)
    with (PASTA / "erp.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(erp[0]))
        w.writeheader()
        w.writerows(erp)

    print(f"Arquivos gerados em {PASTA} (seed={seed}, {n} pedidos por marketplace)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("-n", type=int, default=60, help="pedidos por marketplace")
    args = parser.parse_args()
    PASTA.mkdir(parents=True, exist_ok=True)
    gerar(args.seed, args.n)
