# Roteiro

Cada etapa é pequena e tem testes prontos esperando por você. O ciclo é sempre o mesmo:

1. Abra o arquivo de teste da etapa e **remova a linha `pytestmark = pytest.mark.skip(...)`** (ou o `@pytest.mark.skip`).
2. Rode só aquele teste: `pytest tests/test_xxx.py -v` → vai falhar.
3. Implemente até passar.
4. `ruff check . && ruff format .` e `pytest` completo.
5. Faça **um commit por etapa** (ex.: `feat: adaptador da Shopee`). O histórico conta no portfólio.

---

## Etapa 0 — Ambiente e leitura do código (já funciona)

- Siga o "Como rodar" do README e confirme que `pytest` passa e `conciliador run data/sample` mostra a tabela.
- Leia, nesta ordem: `models.py` → `parsing.py` → `adapters/mercadolivre.py` → `tests/test_adapter_mercadolivre.py`.
- **Objetivo:** entender o padrão que todas as etapas seguintes repetem.

## Etapa 1 — Aquecimento: mais um caso no parser

- Em `tests/test_parsing.py`, adicione um caso para `"  12,50 "` (com espaços) e outro para `"-5,00"`.
- Ajuste `parse_valor_brl` se precisar.
- **Aprende:** `pytest.mark.parametrize`, ciclo teste → código.

## Etapa 2 — Adaptador da Shopee (`adapters/shopee.py`)

- JSON em vez de CSV, timestamp Unix em vez de texto, valor com ponto decimal.
- Crie um `MAPA_STATUS` como no Mercado Livre.
- **Aprende:** `json`, `datetime.fromtimestamp(..., tz=UTC)`, `Decimal` a partir de string.
- **Teste:** `tests/test_adapter_shopee.py`

## Etapa 3 — Adaptador da loja própria (`adapters/loja.py`)

- Use **pandas** (`pd.read_csv`) desta vez, para comparar com a abordagem do `csv` puro.
- Cuidado: leia a coluna `valor` como texto (`dtype={"valor": str}`) para não perder precisão.
- Não converta moeda aqui: guarde `moeda` como veio.
- **Aprende:** `read_csv` com `dtype`, `itertuples()`/`to_dict("records")`, desempacotar em Pydantic (`Pedido(**dados)`).
- **Teste:** `tests/test_adapter_loja.py`

## Etapa 4 — Leitura do ERP (`adapters/erp.py`)

- Mesma ideia; atenção ao `id_externo` numérico (precisa continuar `str`).
- Repare que um canal inválido já gera erro sozinho: é o Pydantic validando o enum.
- **Teste:** `tests/test_adapter_erp.py`
- Neste ponto, `conciliador run data/sample` já deve mostrar os três canais na tabela.

## Etapa 5 — Duplicados (`reconcile.encontrar_duplicados`)

- Primeira versão: um `set` de `(canal, id_externo)` já vistos.
- Desafio opcional: refaça com pandas (`df.duplicated(subset=[...])`) e compare a legibilidade.
- **Teste:** primeira parte de `tests/test_reconcile.py` (você pode remover o skip e deixar os testes da etapa 6 falhando por enquanto, ou rodar só os de duplicados com `pytest tests/test_reconcile.py -k duplicado`).

## Etapa 6 — Conciliação (`reconcile.conciliar`)

Quebre em passos e rode os testes a cada um:

1. Filtrar só pedidos `PAGO` e separar os duplicados.
2. Montar dois DataFrames (`pd.DataFrame([p.model_dump() for p in ...])`).
3. `pd.merge(df_pedidos, df_erp, on=["canal", "id_externo"], how="outer", indicator=True, suffixes=("_canal", "_erp"))`.
4. `left_only` → faltando no ERP; `right_only` → sem pedido no canal; `both` → comparar valores.
5. Converter as linhas de volta para os objetos originais (dica: guarde um dicionário `{(canal, id): pedido}`).

- **Aprende:** o coração do pandas (merge, filtros booleanos, `indicator`).
- **Teste:** `tests/test_reconcile.py`

## Etapa 7 — Conversão de moeda (`currency.Conversor.para_brl`)

- Implemente com cache em dicionário e `quantize(Decimal("0.01"))`.
- Os testes usam uma API falsa: **nenhuma chamada real à internet**.
- Depois, teste manualmente a API real num `python` interativo:
  `from conciliador.currency import buscar_cotacao_frankfurter` e chame com `"USD"` e uma data. Confira a URL base na documentação da Frankfurter.
- **Aprende:** injeção de dependência, cache, `httpx`, tratamento de erro HTTP.
- **Teste:** `tests/test_currency.py`

## Etapa 8 — Exportar pendências (`report.exportar_pendencias`)

- Monte uma lista de dicionários (uma linha por pendência) → `pd.DataFrame(...).to_csv(...)`.
- Nome do arquivo sugerido: `pendencias_AAAA-MM-DD.csv` dentro da pasta `destino`.
- **Teste:** `tests/test_report.py`

## Etapa 9 — Ligar tudo na CLI (`cli.py`)

- Após carregar os pedidos: converter moedas (crie novos `Pedido` com `model_copy(update={...})`), ler o ERP, conciliar.
- Mostrar uma segunda tabela Rich com a contagem de cada tipo de pendência e as 10 maiores divergências.
- Adicionar opções: `--tolerancia` e `--saida` (pasta do CSV).
- **Teste:** crie `tests/test_cli.py` usando `typer.testing.CliRunner` e confira que o comando termina com `exit_code == 0` sobre `data/sample`. Mantenha esse teste sem internet: injete um conversor falso ou use `monkeypatch`.
- **Validação manual:** o gerador planta 1 duplicado e 2 lançamentos órfãos; confira se aparecem.

## Etapa 10 — Acabamento para portfólio

- [ ] GitHub Actions passando (badge no README).
- [ ] Print ou GIF do terminal no README (ex.: com `asciinema` ou um screenshot).
- [ ] Seção "O que aprendi" no README.
- [ ] Código de saída da CLI ≠ 0 quando houver pendências (útil para automação).

## Extras (se quiser ir além)

- **API:** um endpoint FastAPI `POST /conciliar` que recebe os arquivos por upload e devolve o resultado em JSON.
- **Agendamento:** um workflow do GitHub Actions com `schedule` que roda a conciliação e publica o CSV como artefato.
- **Novo canal:** um adaptador da Amazon com formato inventado por você. É a prova de que a arquitetura escala.
