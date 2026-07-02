# Score dos Políticos

**Portal cívico, apartidário e open source** que calcula um **Score de Integridade (0–1000)**
de parlamentares brasileiros — hoje **Deputados Federais**, **Senadores** e um perfil factual
do **Presidente da República** — a partir **exclusivamente de dados públicos oficiais** do
próprio governo (Câmara, Senado, TSE e CGU). Sem banco de dados em produção: um pipeline de
ETL gera arquivos JSON estáticos, servidos por um frontend React/Vite.

Licença: **código sob [MIT](LICENSE)**, **dados gerados sob [CC BY 4.0](DATA_LICENSE.md)**.
Veja [`FEATURES.md`](FEATURES.md) para o que o portal já entrega e o roadmap futuro, e
[`SECURITY.md`](SECURITY.md) para o modelo de integridade dos dados e como reportar problemas.

> ⚠️ **Isenção de responsabilidade**: este é um projeto cívico independente, **apartidário**,
> sem fins lucrativos. O Score é calculado de forma automatizada a partir de dados públicos e
> **não é uma acusação, parecer jurídico ou julgamento de caráter** — é uma leitura factual dos
> dados que a própria administração pública já publica. Sempre confira a fonte oficial antes
> de tomar qualquer decisão com base nele. Veja "Fontes de dados e base legal" abaixo.

## Quickstart (Docker)

```bash
docker compose build
docker compose run --rm app pytest
docker compose run --rm app ruff check .
```

Rode o pipeline completo (gera `data/database.json` a partir das APIs públicas):

```bash
docker compose run --rm app python scripts/run_pipeline.py --use-existing --tse-year 2022
```

Suba o frontend (lê `data/database.json` via volume ao vivo):

```bash
docker compose up --build frontend
# abra http://localhost:8080/
```

Sem Docker, tudo roda localmente com Python 3.12+ (sem dependências de terceiros em runtime —
só `urllib` da stdlib) e Node 22+ para o frontend. Veja [`CLAUDE.md`](CLAUDE.md) para os
comandos locais equivalentes.

## Fontes de dados e base legal

Este projeto **não coleta nenhum dado privado** — consolida dado que os próprios órgãos
públicos já disponibilizam individualmente, sob a **Lei de Acesso à Informação (Lei nº
12.527/2011)** e a **Política de Dados Abertos do Poder Executivo Federal (Decreto nº
8.777/2016)**, que define "dados abertos" como dados sob licença que **exige apenas
atribuição** para reuso e cruzamento livres — é exatamente essa a licença escolhida para os
dados gerados aqui (ver [`DATA_LICENSE.md`](DATA_LICENSE.md)).

**Fontes oficiais consultadas:**

- [Câmara dos Deputados — Dados Abertos](https://dadosabertos.camara.leg.br/)
- [Senado Federal — Dados Abertos](https://legis.senado.leg.br/dadosabertos/)
- [TSE — Dados Abertos](https://dadosabertos.tse.jus.br/) e
  [DivulgaCandContas](https://divulgacandcontas.tse.jus.br/)
- [Portal da Transparência — CGU](https://portaldatransparencia.gov.br/)

**Sobre dados pessoais (LGPD):** o projeto processa apenas dados de **agentes públicos no
exercício da função pública** (gastos de cota, votos, situação de candidatura, remuneração) —
todos já publicados individualmente pelas próprias fontes oficiais antes de qualquer
processamento daqui. Nenhum dado pessoal sensível é coletado.

**Precedente:** a [Operação Serenata de Amor](https://serenata.ai/), mantida pela Open
Knowledge Brasil, faz a mesma categoria de reuso (gastos da cota parlamentar via LAI) há mais
de 5 anos, 100% em código aberto — uma prática estabelecida e aceita no Brasil.

> Isso é uma base **documentada de boa-fé**, não um parecer jurídico formal. Se você for
> publicar/operar uma instância pública deste projeto, recomendamos revisão por um advogado
> antes do lançamento — em especial pelo Score nomear pessoas publicamente.

## O que o portal cobre

Ver [`FEATURES.md`](FEATURES.md) para a lista completa. Resumo:

- **Score de Integridade multidimensional** (custo, produção, ineficiência, incoerência,
  jurídico, sanções) para Deputados Federais e Senadores.
- **Perfil factual** (sem score) do Presidente da República: elegibilidade, subsídio e
  Medidas Provisórias emitidas.
- **Camada eleitoral**: candidatos de todos os cargos (Presidente, Governador, Senador, Dep.
  Federal/Estadual/Distrital) na eleição de referência de 2022, com elegibilidade TSE.
- **Histórico de votação nominal individual** e **gastos no recesso constitucional**.
- Painel com mapa de bolhas, mapa do Brasil, rankings, comparador, busca com deep-link,
  exportação de card como imagem, tema claro/escuro.

## Pipeline de dados (ETL)

Cada estágio grava um artefato determinístico em `data/` (UTF-8, `indent=2`, `sort_keys=True` —
diff-estável). Rode individualmente para depurar, ou use `run_pipeline.py`/
`run_pipeline_senado.py` para orquestrar tudo.

### Câmara dos Deputados

```bash
docker compose run --rm app python scripts/extract_deputies.py
docker compose run --rm app python scripts/enrich_deputies.py
docker compose run --rm app python scripts/extract_expenses.py --year 2026
docker compose run --rm app python scripts/calculate_fiscal_baseline.py
docker compose run --rm app python scripts/build_compensation.py
docker compose run --rm app python scripts/build_performance.py --year 2026 --start-date 2026-01-01
docker compose run --rm app python scripts/build_recess_analysis.py --year 2026 --analysis-end-date 2026-06-16
```

Use `--limit N` para amostras locais pequenas e `--workers 4` para controlar a concorrência.
A análise de recesso usa os períodos fora da sessão legislativa ordinária (art. 57 da
Constituição): 1º de janeiro a 1º de fevereiro, 18 a 31 de julho e 23 a 31 de dezembro.

Sanções do Portal da Transparência (precisa de `PORTAL_TRANSPARENCIA_API_KEY`, ver
"Configuração" abaixo — sem ela, o estágio é pulado graciosamente):

```bash
docker compose run --rm app python scripts/extract_sanctions.py
```

Votações nominais (ineficiência e incoerência — restrito a votações de Plenário):

```bash
docker compose run --rm app python scripts/build_voting_analysis.py \
  --start-date 2026-01-01 --end-date 2026-06-17 --cache-dir data/voting_cache
```

Pilar jurídico (TSE `consulta_cand`, casamento por nome civil + UF):

```bash
# Download automático do CSV oficial (funciona de IP brasileiro; ver aviso abaixo):
docker compose run --rm app python scripts/build_legal_analysis.py --download --year 2022
# Ou apontando para CSV(s) já baixado(s):
docker compose run --rm app python scripts/build_legal_analysis.py --csv data/tse --year 2022
```

> ⚠️ O CDN do TSE (`cdn.tse.jus.br`) bloqueia alguns ambientes fora do Brasil (HTTP 403,
> geobloqueio/WAF). Rodando de IP brasileiro funciona normalmente; fora disso, baixe o zip
> manualmente em <https://dadosabertos.tse.jus.br/dataset/candidatos>, extraia em `data/tse/`
> e use a opção `--csv`.

Camada eleitoral (todos os cargos, mesma fonte TSE) e perfil do Presidente:

```bash
docker compose run --rm app python scripts/extract_electoral.py --csv data/tse --year 2022
docker compose run --rm app python scripts/extract_president.py
```

Fotos dos deputados (o host da Câmara bloqueia hotlink cross-origin; o frontend tenta a foto
local, depois a remota, depois um placeholder):

```bash
docker compose run --rm app python scripts/download_photos.py
```

Consolidação final:

```bash
docker compose run --rm app python scripts/build_database.py
docker compose run --rm app python scripts/write_checksums.py
```

Ou rode tudo de uma vez (reaproveita intermediários já gerados com `--use-existing`):

```bash
docker compose run --rm app python scripts/run_pipeline.py --use-existing --tse-year 2022
```

### Senado Federal

Pipeline independente (não mexe no pipeline federal):

```bash
docker compose run --rm app python scripts/run_pipeline_senado.py
```

Gera `data/database_senado.json` com o **mesmo shape** do `database.json` — o frontend reusa
todos os componentes de UI (`OFFICES["senado"]`, seletor de cargo no Header).

### Sanções completas (retomada incremental)

A varredura das sanções (CEIS/CNEP/CEPIM) cobre **todos os fornecedores** das despesas
(~14 mil) e leva horas (API latency-bound) — por isso é **resumível**: cada fornecedor
consultado com sucesso é gravado num checkpoint append-only
(`data/cache/sanctions/progress.jsonl`), e reexecuções pulam o que já foi feito.

```bash
# Container dedicado, resumível, sobrevive a reinício do Docker:
docker compose up -d sanctions
docker compose logs -f sanctions
docker compose stop sanctions

# Ou execução manual (mesmo motor):
docker compose run --rm app python scripts/extract_sanctions.py --max-seconds 1800
docker compose run --rm app python scripts/extract_sanctions.py --restart   # recomeça do zero
```

### Worker — atualização automática (CI/CD local)

Para ambiente controlado (sem deploy público), o serviço `worker` roda o pipeline num cron
diário, escrevendo em `data/` que o `frontend` serve por volume ao vivo:

```bash
docker compose up -d worker                                              # agenda o cron
docker compose run --rm worker python -m poligrafo_politico.worker --once # roda uma vez agora
```

Gravações de JSON são **atômicas** (arquivo temporário + `os.replace`) — o frontend nunca lê
um `database.json` pela metade durante o reprocessamento.

### Frontend (React + Vite, servido por nginx)

```bash
docker compose up --build frontend           # produção, http://localhost:8080/
docker compose --profile dev up frontend-dev # hot-reload, http://localhost:5173/
```

O diretório `data/` é montado como volume **somente leitura** — rerodar o pipeline atualiza o
site sem rebuild da imagem.

## Configuração

Copie `.env.example` para `.env` (git-ignored — **nunca comite segredos**) e preencha
`PORTAL_TRANSPARENCIA_API_KEY` se quiser rodar o estágio de sanções. Sem a chave, esse estágio
é pulado graciosamente e o resto do pipeline funciona normalmente.

## Backup e Restore

```bash
scripts/backup.sh backup                                    # empacota o projeto (exclui .venv/caches/dist/node_modules)
scripts/backup.sh restore caminho/arquivo.tar.gz --dest /destino
```

## Estrutura do projeto

- `backend/poligrafo_politico/`: pacote Python com clientes de API e os estágios de ETL.
- `scripts/`: wrappers executáveis a partir da raiz do repositório.
- `frontend/`: SPA em React + Vite + TypeScript, servido por nginx, consome `data/*.json`.
- `schemas/`: contratos JSON dos artefatos gerados.
- `tests/`: testes automatizados (nunca chamam APIs de governo ao vivo — usam fixtures/fakes).
- `data/`: artefatos gerados pelo pipeline (git-ignored — regenerável, ver `SECURITY.md`).
- `docs/reference/`: material de referência (doc de API, regras de uso) não versionado no código.
- `docs/archive/`: documentos de planejamento históricos do início do projeto.

## Como contribuir

Issues e Pull Requests são bem-vindos — em especial correções de dados/fontes, novos
cargos/estados (ver o roadmap em [`FEATURES.md`](FEATURES.md)) e melhorias de acessibilidade.
PRs de mudança em ETL/score devem incluir testes (`pytest`, sem rede) e passar por
`ruff check .`; PRs de frontend devem passar por `tsc --noEmit` e `npm run build`. O
[`CLAUDE.md`](CLAUDE.md) documenta as convenções do projeto em detalhe.

## Segurança

Veja [`SECURITY.md`](SECURITY.md) para o modelo de integridade dos dados (como garantir que o
que está publicado não foi alterado) e como reportar uma vulnerabilidade ou um dado incorreto.
