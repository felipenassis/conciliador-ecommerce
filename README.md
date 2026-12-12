# Conciliador de vendas

Cruza os pedidos vendidos no **Mercado Livre**, na **Shopee** e na **loja própria** com o que foi lançado no **ERP** e aponta o que não bate:

- pedidos pagos que não foram lançados no ERP
- lançamentos no ERP sem pedido correspondente
- divergências de valor (com tolerância configurável)
- pedidos duplicados na exportação do canal
- vendas em moeda estrangeira convertidas para BRL pela cotação do dia (API Frankfurter)

Cada canal exporta num formato diferente (CSV com `;` e valores `1.234,56`, JSON com timestamp Unix, CSV com datas ISO e várias moedas). Um **adaptador** por canal converte tudo para um modelo único, validado com Pydantic, antes da conciliação.

> Os dados em `data/sample/` são fictícios e gerados por `scripts/gerar_dados.py`, com problemas plantados de propósito.

## Stack

Python 3.11+ · pandas · Pydantic · Typer + Rich (CLI) · httpx · pytest · ruff · GitHub Actions

## Como rodar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

python scripts/gerar_dados.py      # (re)gera os arquivos de exemplo
conciliador run data/sample        # executa a conciliação
pytest                             # roda os testes
ruff check . && ruff format .      # lint e formatação
```

## Estrutura

```
src/conciliador/
├── models.py          # Pedido e PedidoErp (Pydantic)
├── parsing.py         # conversões de texto (ex.: "1.234,56" -> Decimal)
├── adapters/          # um leitor por canal + leitor do ERP
├── currency.py        # conversão de moeda com cache
├── reconcile.py       # regras de conciliação (pandas merge)
├── report.py          # resumo por canal e exportação das pendências
└── cli.py             # comando `conciliador`
```

## Decisões de projeto

- **`Decimal` para dinheiro**, nunca `float`.
- **Adaptadores isolados**: adicionar um canal novo não exige mexer na conciliação.
- **API injetável no conversor**: os testes não dependem da internet.

## Roteiro de desenvolvimento

Veja [docs/ROADMAP.md](docs/ROADMAP.md).
