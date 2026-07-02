# Backlog

Registro de features e fixes para organizar o trabalho. Não implementado ainda —
ver `STATUS.md` para o que já está pronto. Itens em ordem de registro; a prioridade
sugerida é uma proposta, não uma decisão fechada.

| ID | Tipo | Título | Prioridade sugerida | Status |
| --- | --- | --- | --- | --- |
| FIX-01 | Fix | Automatizar download do CSV do TSE | Alta | ✅ Feito (CDN bloqueia este ambiente) |
| FEAT-01 | Feature | Gráfico de bubbles com filtros (deputado/partido/orientação) | Média | ✅ Feito |
| FEAT-02 | Feature | Redesign do frontend + seletor de tema (claro/escuro/automático) | Alta | ✅ Feito |
| FEAT-03 | Feature | Landing page: carrossel pop-up de insights via arquivo editável (futuro: IA) | Média | ✅ Feito |
| FEAT-04 | Feature | Separar módulos por cargo (federal + estadual): Presidente, Governadores, Senado, Dep. Federais e Estaduais — contexto eleitoral 2026 | Média | 🟡 Fase 1 (Senado) ✅ 2026-06-30 + Fase 2 (camada eleitoral TSE) ✅ 2026-06-29. Faltam Governadores/Dep. Estaduais em exercício |
| FEAT-05 | Feature | Renomear o app para "Score dos Políticos" (Task 18) | Baixa | ✅ Feito |
| FEAT-06 | Feature | Polimento do carrossel (auto-play, transição de slide, entrada em cascata) | Média | ✅ Feito |
| FEAT-07 | Feature | Microinterações & animações (counters, gauge animado, skeleton/toasts/hover) | Média | ✅ Feito |
| FEAT-08 | Feature | Estética moderna (glassmorphism, tipografia de destaque, gradientes de score) | Média | ✅ Feito |
| FEAT-09 | Feature | Layout mais enxuto (descrição colapsável, header reduzido, filtros sticky) | Alta | ✅ Feito |
| FEAT-10 | Feature | Comparador de deputados (lado a lado) | Baixa | ✅ Feito (2026-06-21) |
| FEAT-11 | Feature | Compartilhar/exportar card do deputado como imagem | Baixa | ✅ Feito (2026-06-21) |
| FEAT-12 | Feature | Busca com autocomplete + rota/deep-link por deputado | Média | ✅ Feito |
| FEAT-13 | Feature | Modo scrollytelling (narrativa guiada ao rolar) | Baixa | ✅ Feito (2026-06-28) |
| FEAT-14 | Feature | Painel com mapa do Brasil (clusters alocados por estado) | Média | ✅ Feito (GeoJSON real) |
| FEAT-15 | Feature | Maximizar carrossel/mapa em tela cheia | Baixa | ✅ Feito |
| FEAT-16 | Feature | Mapa: zoom/pan, auto-zoom ao filtrar estado e modos Gasto/Orientação | Média | ✅ Feito |
| FEAT-17 | Feature | Rodapé com a marca Team-Geppetto (logo + crédito) | Baixa | ✅ Feito |
| FEAT-18 | Feature | Mapa: alternar clusters on/off com cartões agregados por estado | Média | ✅ Feito |
| FEAT-19 | Feature | Aba Metodologia + transparência de período/fontes (clareza) | Alta | ✅ Feito |
| FIX-02 | Fix | Cálculos de período: média mensal ÷12 e "anual" misturando CEAP parcial | Alta | ✅ Feito (projeção 12m) |
| FEAT-20 | Feature | Redesenho do score — Fase 1: custo absoluto + eficiência + normalização (sem novo ETL) | Alta | ✅ Feito |
| FEAT-21 | Feature | Redesenho do score — Fase 2: ETL de desfecho de proposições (aprovadas/rejeitadas/leis) + tema → pilar produção legislativa | Alta | ✅ Feito |
| FEAT-22 | Feature | Redesenho do score — Fase 3: camada de tema/impacto ("benefício ao povo"), editorial/IA transparente | Média | ✅ Feito |
| FEAT-23 | Feature | Sinal factual de "interesse próprio" (proposições sobre remuneração/privilégio parlamentar), informativo e fora do score | Média | ✅ Feito (2026-06-21) |
| FEAT-24 | Fix/Feature | Produção "sem dado" tratada como neutra (não penalizar suplentes sem autoria na base) | Média | ✅ Feito (2026-06-21) |
| FEAT-25 | Feature | Aba/painel de rankings (maiores gastões, viraram lei, maior penalidade) a partir dos `rankings` já gerados | Média | ✅ Feito (2026-06-21) |
| FIX-03 | Fix | Card do deputado abria atrás do cluster maximizado (z-index) | Alta | ✅ Feito (2026-06-21) |
| FIX-04 | Fix | Valores do painel lateral do carrossel estouravam a formatação (auto-fit) | Média | ✅ Feito (2026-06-21) |
| FIX-05 | Fix | Portal client: retry em `OSError` (BrokenPipe/ConnectionReset) — broken pipe derrubava a varredura | Alta | ✅ Feito (2026-06-22) |
| FEAT-26 | Feature | CI/CD local: container `worker` com cron diário (02:00 BRT) atualizando `data/` | Alta | ✅ Feito (2026-06-21) |
| FEAT-27 | Feature | Deploy do frontend em Cloudflare Pages | Média | Adiado (após portal maduro/testado) |
| FEAT-28 | Feature | Sanções: varredura completa (14.318) com retomada incremental (checkpoint + orçamento de tempo) | Alta | ✅ Feito (2026-06-27: 14.318 consultados, 15 sanções, 15 deputados penalizados) |
| FEAT-29 | Feature | Pilar jurídico real: inelegibilidades/processos TSE/CNJ + contas de campanha rejeitadas | Alta | ⏸️ Adiado (spike 2026-06-28: contas rejeitadas NÃO vêm em bulk no TSE; deputados em exercício são todos APTO; CNJ tem reCAPTCHA → Opção 1 vazia. Sinal de elegibilidade migra p/ a camada eleitoral, FEAT-04 Fase 2) |
| FEAT-30 | Feature | Camada de IA: sumarização temática + painel "Discurso × Prática" (discurso × voto) | Média | Backlog |
| FEAT-31 | Feature | Frentes parlamentares por deputado (membership, factual) | Média | ✅ Feito (2026-06-22) |
| FEAT-32 | Feature | Extrator de emendas parlamentares (novo ETL) | Média | ✅ Feito (2026-06-22) |
| FEAT-33 | Feature | Pré-agregar `expenses.json` (53 MB) para acelerar o `build_database`/worker | Média | ✅ Feito (2026-06-22) |
| FEAT-34 | Feature | Governança de segredos via CI secrets (pré-requisito do deploy FEAT-27) | Baixa | Backlog |
| FEAT-35 | Feature | Lista COMPLETA das proposições de autoria por deputado (todos os desfechos), com ementa/tema/link — arquivo por deputado sob demanda | Alta | ✅ Feito (2026-06-28) |
| FEAT-36 | Feature | Perfil COMPLETO por cargo: levar todo o detalhe que temos do Dep. Federal (score, pilares, gastos, votações, produção, remuneração, cards) para Senadores, Dep. Estaduais, Governadores e Presidente — mantendo as features atuais da UI | Alta | 🟡 Fase 1 (Senado) ✅ 2026-06-30 + Fase 1b (Presidente, perfil factual) ✅ 2026-06-30. Faltam Governadores/Dep. Estaduais |
| FEAT-37 | Feature | Histórico de votação nominal individual (data/descrição/voto/resultado) e gastos no recesso no card do parlamentar, Câmara + Senado | Alta | ✅ Feito (2026-06-30) |
| FEAT-38 | Feature | Perfil por cargo municipal: Prefeitos e Vereadores (~5.570 municípios) — extensão da FEAT-04/FEAT-36 ao nível municipal | Baixa | Backlog (exploratório) |

---

## Ordem de prioridade (roadmap)

Critério: **impacto** (valor de UX / o que o usuário pediu) × **esforço** × **risco/dependências**.
São duas trilhas paralelas — **produto/UX** (frontend) e **dados/infra** (ETL) — que não competem
entre si. Sequência sugerida dentro de cada trilha:

### Trilha Produto / UX (frontend) — pendentes

> Já entregues (ver `STATUS.md`): FEAT-06/07/08/09/12 (Task 20), FEAT-03 (landing), FEAT-14/15/16/18
> (mapa do Brasil), FEAT-25 (Rankings), FEAT-23 (interesse próprio), FEAT-10 (comparador), FEAT-11
> (exportar card) e FEAT-13 (scrollytelling). **Resta:**

| Prio | Item | Por quê | Esforço |
| --- | --- | --- | --- |
| **P4 — Estratégico** | FEAT-04 — Separar por cargo (federal + **estadual**: Governadores e Dep. Estaduais) — contexto eleitoral 2026. **Fase 1 Senado ✅ 2026-06-30 + Fase 2 camada eleitoral TSE ✅ 2026-06-29** — faltam estaduais/governadores em exercício | Mudança arquitetural grande + **27 fontes estaduais fragmentadas**; fasear (Senado✅ → TSE eleitoral✅ → ALs/Governadores incrementais) | Alto |
| **P4 — Estratégico** | FEAT-36 — Perfil **completo** por cargo (Senado, Dep. Estadual, Governador, Presidente): mesma profundidade do Dep. Federal (score/pilares/gastos/votações/produção/cards), mantendo as features atuais da UI. **Senado ✅ 2026-06-30 · Presidente ✅ 2026-06-30 (perfil factual, sem score — aba própria)** | Generaliza a entidade + **score modular por cargo** (Executivo não tem votações/produção); reaproveita o seletor da FEAT-04. Mesmas 27 fontes estaduais → fasear (Senado✅ → Presidente✅ → Governadores → ALs) | Alto |
| **P5 — Exploratório** | FEAT-38 — Perfil municipal: Prefeitos e Vereadores (~5.570 municípios) | Escala 2 ordens de grandeza maior que o problema estadual (27 → 5.570 fontes); só a camada eleitoral (TSE) sai barata, o resto exige spike de viabilidade cidade a cidade | Muito alto |

### Trilha Dados / Infra (ETL) — ver `STATUS.md`

| Prio | Item |
| --- | --- |
| ~~**P1**~~ | ✅ **Feito (2026-06-21)** — Reaplicada a incoerência por bloco (`build_voting_analysis` com `--cache-dir`) e remontado o `database.json`: votos vinculantes 6.740→13.461, deputados com divergência 117→159 |
| ~~**P2**~~ | ✅ **Feito (2026-06-27)** — **FEAT-28** — Sanções completas: **14.318 consultados** (retomada incremental), 15 sanções CEIS → 15 deputados com penalidade; container `sanctions` parado |
| ~~**P2**~~ | ✅ **Feito (2026-06-21)** — **FEAT-26** — CI/CD **local**: serviço `worker` (cron diário, agora `Asia/Dubai`), escrita atômica e `last_run.json` |
| ~~**P3**~~ | ✅ **Feito (2026-06-22)** — **FEAT-33** — Pré-agregação `expenses.json` (51→4,6 MB; build idêntico; worker `--use-existing` ~0,3 s) |
| ~~**P3**~~ | ✅ **Feito (2026-06-22)** — **FEAT-31** (frentes parlamentares) · **FEAT-32** (emendas individuais) |
| **P4** | **FEAT-30** — Camada de IA: sumarização temática + painel "Discurso × Prática" (exige decisão de orçamento) |
| **P5 — Adiado** | **FEAT-29** — Pilar jurídico real (spike 2026-06-28: Opção 1 vazia — contas rejeitadas não vêm em bulk no TSE, deputados em exercício todos APTO, CNJ com reCAPTCHA; o sinal de elegibilidade migra p/ FEAT-04 Fase 2) · **FEAT-27** — Deploy Cloudflare Pages (após portal maduro) · **FEAT-34** — Segredos via CI (pré-req. do deploy) |

> Recomendação (2026-06-23): com sanções resumíveis, CI/CD local, frentes, emendas e pré-agregação
> entregues, restam basicamente itens **adiados por decisão** (jurídico/deploy) ou que **exigem
> orçamento** (IA, FEAT-30). A maior alavancagem agora é **concluir a varredura de sanções** e, em
> produto, decidir entre **FEAT-30 (IA)** e os estratégicos **FEAT-13/FEAT-04**.

---

## FIX-01 — Automatizar a coleta de dados do TSE (download do CSV)

**Descrição (pedido):** Atualizar a forma como a coleta dos dados do TSE é feita,
automatizar o processo de baixar o CSV.

**Contexto:** hoje o `consulta_cand` é baixado manualmente e apontado via
`--tse-csv` (ver `tse.py` / `legal_analysis.py`). Há um padrão de URL conhecido:
`https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/consulta_cand_<ano>.zip`.

**Notas técnicas:**
- Adicionar download + unzip no `tse.py` (ex.: `download_consulta_cand(year, dest)`),
  reaproveitando o padrão resiliente de `download_photos.py` (retry/backoff).
- Extrair os CSVs por UF do zip e alimentar `load_candidates`.
- Wirar no `legal_analysis.main()` / `run_pipeline` com flag `--tse-year` (sem
  precisar do `--tse-csv` quando o download estiver disponível).
- ⚠️ O CDN do TSE bloqueou acesso de alguns ambientes (403); manter o caminho de
  arquivo local como fallback.

**Critérios de aceite:** um comando baixa, extrai e ingere o `consulta_cand` do ano
indicado, gerando `legal_analysis.json`; arquivo local continua funcionando.

**Implementado (2026-06-18):** `tse.download_consulta_cand(year, dest)` baixa+extrai o
zip (retry/backoff, headers de navegador, pula se CSVs já existem); wired em
`build_legal_analysis.py --download --year` e em `run_pipeline.py --tse-year` (auto-download
em `data/tse`). Fallback de arquivo local mantido. Coberto por testes (zip sintético).

**Resolução do bloqueio (2026-06-28):** o 403 do `cdn.tse.jus.br` era **geobloqueio/WAF** (IP fora do
Brasil). De um **IP brasileiro** o CDN responde **200** — validado de ponta a ponta:
`consulta_cand_2022.zip` (4,4 MB, `application/zip`, assinatura `PK`) baixa e extrai **29 CSVs em
~3,5 s**; `prestacao_contas` e `dadosabertos.tse.jus.br` também 200. **Solução:** rodar o estágio TSE
(`--tse-year`) **a partir do Brasil** (host/worker em rede BR); o fallback de arquivo local segue para
ambientes fora do país. (`consulta_cand_2026.zip` ainda **404** — registro de candidaturas 2026 só em
ago/2026.)

---

## FEAT-01 — Gráfico de bubbles com filtros (deputado, partido, orientação)

**Descrição (pedido):** Incluir um gráfico de bubbles, com filtro de deputados,
partido e orientação (esquerda, centro ou direita).

**Notas técnicas:**
- Recharts `ScatterChart` + `ZAxis` (tamanho da bolha). Eixos candidatos: gasto vs.
  integridade vs. custo público (tamanho). Cor por partido (já existe `partyColor`).
- Filtros novos: por deputado (busca), por partido (existe) e por **orientação
  ideológica** (esquerda/centro/direita).
- ⚠️ A classificação esquerda/centro/direita é **editorial/subjetiva**: definir um
  mapa partido→espectro documentado e versionado (ex.: `frontend/src/lib/spectrum.ts`)
  com fonte/critério explícito, exibindo um aviso de metodologia no app.

**Critérios de aceite:** gráfico de bolhas interativo, filtrável por deputado,
partido e orientação, com legenda e tooltip por candidato.

**Implementado (2026-06-18):** `lib/spectrum.ts` (mapa partido→espectro, editorial,
com aviso de metodologia exibido no app); filtro de **orientação** adicionado aos
filtros globais (`data.ts` + `Filters.tsx`); `charts/BubbleChart.tsx` (cor por
orientação, tamanho = custo público/ano, faixas de score sombreadas, tooltip rico,
legenda com contagem) como centerpiece do Painel; `charts/SpectrumChart.tsx`
(integridade média por orientação) na aba Partidos; `ScoreDistribution` ganhou
rótulos de valor; `PartyScatter` removido (superado pelo bubble). Build Docker (tsc
strict) e bundle servido validados.

**Refinamento (Task 17) — gráfico de bolhas clusterizado:** pedido de um gráfico em
bolhas com **um cluster por partido** e, dentro de cada cluster, bolhas com **foto e
nome** dos deputados, mostrando **quem são os partidos e deputados mais gastões de
dinheiro público**, com opção de **mudar o agrupamento por estado ou orientação**.
Implementado (2026-06-18): `lib/pack.ts` (port determinístico do `packSiblings`
front-chain do d3, **sem nova dependência** — `node_modules` é instalado só no build);
`charts/ClusterBubbleChart.tsx` (clusters por partido/estado/orientação via seletor
segmentado; bolha = deputado, **área ∝ custo público anual estimado**, escala global
para comparabilidade entre clusters; foto recortada em círculo com fallback para
iniciais; rótulo de nome nas bolhas grandes; os **5 maiores gastões** ganham anel
dourado 🏆; clusters ordenados do que mais gasta para o que menos gasta — orientação
mantém a ordem editorial; tooltip por deputado; clique abre o `DeputyDetail`).
`lib/colors.ts` ganhou `paletteColor(key)` genérico (cor determinística por
partido/estado); `format.ts` ganhou `fmtCompactCurrency`. Novo gráfico é o centerpiece
do Painel; o scatter anterior virou "Dispersão". Typecheck `tsc --noEmit` (strict) ok.

**Refinamentos de UX (Task 17, iterações seguintes):** (1) **animação** — bolhas
flutuam continuamente (duração/atraso dessincronizados por deputado) e crescem no
hover; respeita `prefers-reduced-motion`. (2) **Spotlight** no hover — a foto em foco
se destaca e o resto esmaece em cinza (CSS `:has`, sem re-render). (3) **Nome só no
hover** (rótulos fixos removidos). (4) **Pódio 🥇🥈🥉** dos três maiores gastões no
topo do painel, **reativo aos filtros** (substituiu o anel dourado dos top-5;
medalhas ouro/prata/bronze também nas bolhas). (5) **Callout enxuto** com os três
básicos — Gasto CEAP no ano, taxa de ausência e custo público anual; clique abre o
card completo. (6) Correção: o callout não aparecia (estava fora do container
posicionado) — tudo passou a um `.cluster-root` posicionado, fazendo o callout
funcionar tanto nas bolhas quanto no pódio. Rebuild Docker e `tsc` strict validados.

---

## FEAT-02 — Redesign do frontend (tema claro/escuro/automático e mais clareza)

**Descrição (pedido):** Melhorar o frontend, está confuso; tem que ser uma cor clara
que traga um senso de clareza. Incluir a opção de selecionar o tema **claro / escuro
/ automático**.

**Notas técnicas:**
- Reescrever os design tokens em `frontend/src/index.css` como **variáveis CSS por
  tema** (claro e escuro), trocadas por `:root[data-theme="light|dark"]`; manter as
  cores semânticas do score (verde/amarelo/vermelho) consistentes nos dois temas.
- **Seletor de tema** (claro/escuro/automático) no cabeçalho:
  - `claro`/`escuro`: força `data-theme`.
  - `automático`: segue `prefers-color-scheme` (via `matchMedia`, reagindo a
    mudanças do SO).
  - Persistir a escolha em `localStorage`; **padrão = claro** (foco em clareza).
  - Evitar flash de tema errado (aplicar o tema antes do paint, ex.: script inline
    no `index.html` ou no `main.tsx`).
- Revisar hierarquia de informação: reduzir densidade dos cards, melhorar espaçamento
  e foco; revisar o velocímetro e os gráficos (cores dos eixos/tooltips) para ambos
  os temas.
- Acessibilidade: contraste AA em claro e escuro, foco de teclado no modal.

**Critérios de aceite:** interface clara e legível (padrão claro); seletor
claro/escuro/automático funcional, persistente e sem flash; "automático" acompanha o
SO; gráficos e velocímetro legíveis nos dois temas; sem regressão de funcionalidades.

**Implementado (2026-06-18):** tokens por tema em `index.css`
(`:root[data-theme="light|dark"]`, padrão claro); `lib/theme.tsx` (ThemeProvider +
`useTheme` + `chartColors`), persistência em `localStorage`, `auto` via `matchMedia`
reagindo ao SO, script anti-flash no `index.html`; seletor ☀/☾/◑ no header
(`ThemeToggle`); 4 gráficos Recharts recebem cores do tema (eixos/grid/tooltip).
Build Docker validado (tsc strict) e assets servidos conferidos. Pendências menores:
placeholder do avatar e cores dos pilares seguem fixas (vivas, funcionam nos 2 temas).

---

## FEAT-03 — Landing page inicial com insights (carrossel pop-up, alimentado por arquivo)

**Descrição (pedido):** Incluir uma landing page inicial, com insights sobre os
partidos, candidatos, pré-candidatos, custo individual de cada candidato — incluindo
uma comparação com o salário mínimo de cada indivíduo, buscando mostrar a
discrepância entre salário e benefícios de uma pessoa comum vs. político.

**Refinamento (Task 17):**
- Os cards da landing devem ser **alimentados por um arquivo externo editável**
  (YAML/JSON) — o usuário edita o conteúdo sem mexer no código.
- Ao abrir a página, apresentar os insights em **carrossel dentro de um pop-up
  (modal)**.
- A feature deve ser **flexível para, no futuro, ser alimentada pela IA** com
  insights dinâmicos, escritos para **persuadir/gerar reflexão** no leitor.

**Notas técnicas:**
- **Fonte de conteúdo:** arquivo versionado servido como dado estático, ex.
  `data/insights.json` (ou `.yaml` convertido em build) montado/servido como os
  demais artefatos; recarregável sem rebuild (mesma estratégia de volume do
  `database.json`). Definir um **schema estável** para os cards, ex.:
  `{ id, title, body, kind, emphasis, metric?, source?, cta?, weight?, enabled?, expires_at? }`
  — `kind` (ex.: `stat`, `comparison`, `quote`, `reflection`), `metric` para números
  derivados (placeholder substituível por valor real), `source`/ressalva para
  transparência. Schema em `schemas/insights.schema.json`.
- **Geração:** dois modos consumindo o mesmo schema — (a) **manual** (usuário
  edita o arquivo) e (b) **build-time** (um script gera insights a partir do
  `database.json`, ex.: custo público vs. salário mínimo, maiores discrepâncias);
  (c) futura **IA** preenchendo `body`/`reflection` a partir de métricas — deixar a
  fronteira "número factual × texto persuasivo" explícita, com a IA limitada ao texto
  e os números vindo dos dados (evitar alucinação de fatos).
- **UI:** componente de carrossel em modal no carregamento (auto-play opcional,
  navegação por teclado/ swipe, "não mostrar novamente" em `localStorage`,
  acessível: foco preso, Esc fecha). Respeitar o tema (FEAT-02).
- Comparativo **custo público individual vs. salário mínimo**: usar
  `compensation.estimated_public_cost.annual_max_with_office_and_housing`; salário
  mínimo como valor versionado no arquivo de conteúdo (não hardcoded).
- ⚠️ "Pré-candidatos" de 2026 ainda não existem (registro no TSE só em ago/2026);
  até lá usar deputados em exercício / eleição de referência e rotular claramente.

**Critérios de aceite:** pop-up com carrossel de insights ao abrir a página, lido de
um arquivo externo editável (schema documentado); cards renderizam título/corpo/
métrica/fonte; "não mostrar novamente" persiste; números factuais vêm dos dados e o
texto é substituível por IA no futuro; comparativo custo×salário mínimo presente, com
ressalvas; respeita o tema claro/escuro.

**Implementado (2026-06-18):** gerador `insights.py` → `data/insights.json` (arquivo
**editável e versionado**, schema `insights.schema.json`): **números factuais** derivados
do `database.json` (custo médio × salário mínimo, maior gastão, total que virou lei, score
médio) + um card de reflexão **editorial** (texto editável; fronteira número=dado /
texto=editorial preservada). **Salário mínimo é versionado e editável** (`minimum_wage_monthly`,
`--minimum-wage`, com nota de referência) — não hard-coded no frontend. `build-insights` no
`pyproject`, `scripts/build_insights.py`, wired no `run_pipeline` (gera após o database) e em
`copy-data.mjs` (dev). Frontend `InsightsModal` (carrossel em modal): abre ao carregar
(salvo **"não mostrar novamente"** em `localStorage`), navegação por setas/teclado/dots,
**Esc fecha**, `role="dialog"`/`aria-modal`, respeita o tema (glassmorphism); botão
**💡 Destaques** nas abas para reabrir. Testes (`test_insights.py`, inclusive não corromper o
texto na formatação de moeda). 54 testes, ruff limpo; `insights.json` servido em 200.

**Refino de UI/UX + mais cards (2026-06-18):** cards redesenhados — **chip de categoria**
(`label`), **métrica-herói** com gradiente, **faixa de acento por ênfase** e contador n/N —
e ampliados para **11 cards focados em salários e benefícios**: subsídio mensal (≈30 salários
mínimos), custo anual, **verba de gabinete**, **auxílio-moradia**, **CEAP**, **ajuda de custo**
(início/fim de mandato), **gasto no recesso**, recorde de custo, viraram lei, score médio +
reflexão cívica. Rótulos **factuais e honestos** (ex.: verba de gabinete é p/ contratar
assessores, não renda pessoal); a mensagem cívica forte ("quem sustenta é você") fica no card
**reflexão** (editorial), preservando a fronteira fato × opinião.

**Cards de reflexão + carrossel aleatório (2026-06-19):** a partir do `insights.txt`, adicionei
**12 cards editoriais** de reflexão/indignação/motivação sobre o sistema de privilégios
(saúde fila×VIP, auxílio-moradia, salário mínimo, cota×nota fiscal, segurança/carro blindado,
foro privilegiado, demissão×faltas, "pele em risco", "representantes ou chefes?", imposto como
confisco, e 2 de **motivação ao voto consciente**) — apartidários, **sem citar pessoas**, kind
`quote`/`reflection` com chip de categoria. Total: **23 cards** no `insights.json` editável (11
factuais + 12 reflexão). Carrossel agora **embaralha e mostra um subconjunto aleatório de 10**
a cada abertura; **auto-avanço** (6s, barra de progresso) + setas/dots/teclado, **pausa no
hover**, respeita `prefers-reduced-motion`. Card com **fundo branco/sólido** (`--bg-soft`),
métrica-herói e faixa de acento. Ética preservada: reflexões são opinião cívica, separadas dos
fatos e do score.

---

## FEAT-04 — Separar módulos por cargo (federal e estadual) — contexto eleitoral 2026

**Descrição (pedido):** separar os módulos por cargo. Inicialmente Presidente / Senado /
Deputados (Federais). **Expandido (2026-06-28):** como **2026 é eleição geral**, incluir também os
cargos **estaduais** — **Governadores** e **Deputados Estaduais** (além de Presidente, Senadores e
Deputados Federais).

**Cargos a cobrir:**
- **Deputados Federais** — ✅ já temos (Câmara Dados Abertos).
- **Senadores** — API de Dados Abertos do Senado.
- **Presidente** — sem casa legislativa.
- **Governadores** (27) — sem casa legislativa; dados estaduais.
- **Deputados Estaduais** (~1.059, em 27 Assembleias Legislativas).

**Notas técnicas — arquitetura:**
- Generalizar o ETL e o score para um **modelo por cargo/esfera** (federal × estadual; com casa
  legislativa × executivo). Reaproveitar os pilares comuns; alguns pilares só existem para certos
  cargos (ex.: votações/produção legislativa não se aplicam ao Executivo).
- Frontend com **seletor de cargo + UF** (ex.: "Deputados Estaduais · SP"); URL/deep-link por cargo.
- `database.json` por cargo (ou um índice + arquivos por cargo) para não inflar um único arquivo.

**Notas técnicas — fontes (o ponto crítico):**
- **Senado:** `https://legis.senado.leg.br/dadosabertos/` — cliente análogo ao `camara.py`
  (senadores, despesas/CEAPS, votações). Unificado e factível.
- **TSE (fonte UNIFICADA p/ todos os cargos):** `consulta_cand` e **prestação de contas** cobrem
  candidaturas e contas de campanha de **todos os cargos em 2026** (Presidente, Governador, Senador,
  Dep. Federal e Estadual). É a base natural para a camada **eleitoral** (candidatos/pré-candidatos),
  não só "em exercício". ✅ **Desbloqueado (2026-06-28):** o CDN do TSE (era 403 por geobloqueio)
  responde **200 de IP brasileiro** — auto-download validado (`--tse-year`). `consulta_cand_2026` é
  publicado só em **ago/2026** (registro de candidaturas); até lá, prototipar com 2022.
- **Governadores:** gasto/atos no **Portal da Transparência de cada estado** — **27 portais
  fragmentados**, sem padrão/API comum. Alguns têm dados abertos; muitos exigem scraping.
- **Deputados Estaduais:** **27 Assembleias Legislativas**, cada uma com portal/sistema próprio —
  **sem API unificada** como a da Câmara. Cobertura desigual (algumas ALs têm dados abertos
  decentes; outras quase nada). É o maior desafio de dados do projeto.

**⚠️ Escopo/risco:** a expansão estadual **multiplica a complexidade de fontes** (de 1 API federal
para 27+ fontes heterogêneas). Recomenda-se **fasear** e medir viabilidade por fonte antes de
prometer cobertura (como no spike da FEAT-29).

**Fases sugeridas:**
1. **Senado** (API unificada — baixo risco; reaproveita o padrão do `camara.py`).
2. **Camada eleitoral 2026 via TSE** (candidatos de **todos** os cargos: Presidente, Governador,
   Senador, Dep. Federal/Estadual) — candidatura + contas de campanha; um cargo "novo" sai
   praticamente de graça do mesmo CSV. Frontend ganha o seletor de cargo/UF. **Absorve o pilar
   jurídico (FEAT-29):** o sinal de **elegibilidade APTO/INAPTO por candidato** (que o spike 2026-06-28
   mostrou ser **vazio** para os deputados em exercício — todos APTO — mas **valioso por candidato**)
   entra aqui, no lugar certo. ⚠️ Contas de campanha rejeitadas **não vêm em bulk** no TSE (só na API
   DivulgaCandContas per-candidato, frágil) — ver FEAT-29.
3. **Deputados Estaduais — em exercício**: *spike* de viabilidade por estado; começar pelas ALs com
   dados abertos (ex.: SP/MG/…); incremental, estado a estado, com *skip* gracioso onde não houver
   fonte.
4. **Governadores — gastos/atos**: idem, portais estaduais, incremental.

**Critérios de aceite:** modelo de dados e score **por cargo**; Senado consumindo a API do Senado;
**camada eleitoral 2026 (TSE) cobrindo todos os cargos** com candidatura + contas; frontend com
seleção de cargo + UF; Deputados Estaduais e Governadores entrando de forma **incremental** por
estado, com cobertura/limitações documentadas na Metodologia.

**Fase 2 — Camada eleitoral (TSE) ✅ (2026-06-29) [Opção 2 do `ULTIMO_CHAT.txt`]:** novo ETL
`electoral.py` lê o `consulta_cand` (os 29 CSVs já em `data/tse/`) para **todos os 6 cargos titulares**
(Presidente, Governador, Senador, Dep. Federal, Estadual e Distrital — exclui vice/suplente) e grava a
camada **fatiada por cargo/UF** (`data/electoral/<ano>/<cargo>/<UF>.json` + `index.json`), no padrão
das proposições (git-ignored, servida por volume, carregada sob demanda). `tse.py` ganhou
`load_all_candidates`/`ELECTORAL_POSITIONS` e os campos de cargo no `normalize_candidate`. Cada
candidato carrega o sinal **factual** de **elegibilidade APTO/INAPTO** + resultado do pleito —
**informativo, fora do score** (decisão do usuário). Wiring: schema `electoral.schema.json`,
`scripts/extract_electoral.py`, entrypoint `extract-electoral`, estágio no `run_pipeline` (graceful,
reusa a fonte TSE do pilar legal), `.gitignore`. **Frontend:** nova aba **Eleição 2022** — seletor de
**cargo + UF** (lê o índice), lista de candidatos com nome de urna, partido, **badge APTO/INAPTO** e 🏆
eleito, busca, contadores (N candidatos · N inaptos · eleitos), **card do candidato** (modal) e
**deep-link** (`epos`/`euf`/`ecand`); seção nova na Metodologia. `lib/electoral.ts` (fetch+cache),
tipos, `copy-data.mjs` (copia recursiva). **Execução real 2022:** 28.461 candidatos, **2.734 INAPTO**,
109 shards (~7 MB); contagens batem com os números oficiais (10.630 cand. a Dep. Federal → 513 eleitos;
27 senadores eleitos). Caso **Deltan Dallagnol** (PR, Dep. Federal) validado: **INAPTO / ELEITO POR
QP**. 6 testes novos (88 no total), ruff limpo, `tsc` strict + `vite build` ok, serve em 200.
**Pendente (próximas fases):** Senado via API do Senado (Fase 1), Dep. Estaduais/Governadores em
exercício (Fases 3–4) e a reaplicação com `consulta_cand_2026` (ago/2026).

---

## FEAT-05 — Renomear o app para "Score dos Políticos" (Task 18)

**Descrição (pedido):** o nome do app deve ser **"Score dos Políticos"**; o tagline
não se chama mais "O SERASA dos políticos" nem "Polígrafo".

**Critérios de aceite:** nome novo na marca, no título da aba e no cabeçalho; sem
"SERASA"/"Polígrafo" na interface.

**Implementado (2026-06-18):** `components/Header.tsx` (brand e `<h1>` agora
"Score dos Políticos", antes "O SERASA dos políticos"); `index.html` (`<title>` e
`<meta name="description">`). Mantidos intencionalmente (são internos, não
voltados ao usuário): o id npm `poligrafo-politico-frontend` em `package.json` e a
chave de `localStorage` `poligrafo-theme` (renomear resetaria a preferência de tema
dos usuários). Rebuild Docker validado.

---

> **Melhorias de UI/UX (Task 20).** O usuário pediu uma interface mais moderna,
> elegante, interativa e chamativa, e menos poluída. O carrossel de clusters e a nova
> cor dos cards já foram entregues (ver FEAT-01, refinamento de carrossel). As demais
> sugestões aprovadas ficam registradas abaixo (FEAT-06 a FEAT-14).

## FEAT-06 — Polimento do carrossel (auto-play, transição, entrada em cascata)

**Descrição:** deixar o carrossel de clusters mais vivo.

**Notas técnicas:**
- **Auto-play** opcional (avança ~6s), com botão ⏯ e **pausa no hover/foco**;
  respeitar `prefers-reduced-motion`.
- **Transição de slide** suave (fade/slide) ao trocar de cluster (CSS ou
  `framer-motion`).
- **Entrada em cascata** das bolhas ao abrir um cluster (stagger por índice).

**Critérios de aceite:** troca de slide animada; auto-play pausável e acessível;
bolhas surgem em cascata; sem custo de performance perceptível.

**Implementado (2026-06-18):** botão **▶/⏸** na barra do carrossel — auto-play avança
a cada 6s, **pausa no hover** (callout aberto) e é ocultado/desligado sob
`prefers-reduced-motion`. **Transição de slide**: o `<svg>` é remontado por `key`
(`groupBy-cluster`) e faz `slideFade` (fade + leve translate). **Entrada em cascata**:
bolhas com `bubbleIn` (opacidade) + `bubblePopIn` (escala) escalonadas por índice via
`--in-delay`; usei `animation-fill-mode: backwards` para não travar o transform e
preservar o hover/scale após a entrada. Tudo desativado em `prefers-reduced-motion`.

## FEAT-07 — Microinterações & animações

**Descrição:** dar feedback e encanto às interações.

**Notas técnicas:**
- **Counters animados** no `SummaryBar` (números "contam" de 0 ao valor) e
  **velocímetro/score** animando até a posição.
- **Skeletons** de carregamento (em vez do spinner), **toasts** para ações e
  **hover states** consistentes nos cards de deputado.

**Critérios de aceite:** números e gauge animam ao carregar/filtrar; estados de
carregamento e feedback visíveis; respeita `prefers-reduced-motion`.

**Implementado (2026-06-18):** `components/AnimatedNumber.tsx` (`useCountUp`
easeOutCubic — conta de 0 na 1ª montagem e do valor atual em mudanças); aplicado aos
5 KPIs do `SummaryBar` e ao número/agulha do `Gauge`. `components/LoadingSkeleton.tsx`
(shimmer de header+KPIs+grid) substitui o spinner no carregamento. Hover dos cards
mais rico (elevação + sombra de acento, foco acessível, "pop" no score). Sistema de
**toasts** (`components/Toast.tsx` — `ToastProvider`/`useToast`, no `main.tsx`),
usado no copiar-link (FEAT-12). Tudo respeita `prefers-reduced-motion`. Também (ajuste
de carrossel): painel de stats à **direita do cluster** com **nº de deputados** e
**gasto total** em fonte grande (`Space Grotesk`), contadores animados e cor do cluster.

## FEAT-08 — Estética moderna

**Descrição:** visual contemporâneo e coeso, nos dois temas.

**Notas técnicas:**
- **Glassmorphism** leve nos painéis (blur + transparência) sobre o gradiente de
  fundo já existente.
- **Tipografia de destaque**: usar `Space Grotesk` (já carregada) em números grandes
  e headlines.
- **Paleta de score** mais rica: gradientes verde→amarelo→vermelho nas barras e no
  gauge.

**Critérios de aceite:** painéis com profundidade/vidro; números de destaque com a
fonte display; gradientes de score; contraste AA em claro e escuro.

**Implementado (2026-06-18):** tokens `--glass`/`--glass-border`/`--glass-sheen` por
tema; `.panel` e `.kpi` com fundo translúcido + `backdrop-filter: blur+saturate`,
borda de vidro e brilho interno no topo. **Tipografia** `Space Grotesk` no `<h1>`, nos
`h2` dos painéis e nos números do pódio (KPIs e velocímetro já usavam). **Gradiente de
score** no velocímetro (`Gauge.tsx`): arco contínuo vermelho→âmbar→verde sobre trilho
neutro (`<linearGradient>`), com agulha/leitura coloridas pela faixa.

## FEAT-09 — Layout mais enxuto

**Descrição:** reduzir poluição e rolagem.

**Notas técnicas:**
- **Descrições colapsáveis** (texto longo dos painéis atrás de um "ⓘ").
- **Header reduzido** e textos mais curtos.
- **Barra de filtros sticky** ao rolar, com a contagem de resultados.

**Critérios de aceite:** menos densidade na primeira dobra; filtros acessíveis ao
rolar; nenhuma funcionalidade perdida.

**Implementado (2026-06-18):** novo `components/InfoNote.tsx` (`<details>` nativo, sem
JS) — as descrições longas dos painéis do Painel viraram um chip **"ⓘ Como ler"**
colapsável. **Header reduzido** (menos padding, `<h1>` menor, lead/chips compactos). A
**barra de filtros** já era `position: sticky; top: 0` com fundo blur (confirmado).

## FEAT-10 — Comparador de deputados

**Descrição:** selecionar 2–3 deputados e comparar lado a lado (score por pilar,
custo, gastos, ausência, etc.).

**Critérios de aceite:** seleção múltipla; painel comparativo; limpar seleção.

**Implementado (2026-06-21):** nova aba **Comparar** (`components/Compare.tsx`, registrada em
`lib/url.ts` e no `App`; filtros ocultos nela). Picker com **autocomplete** (reusa as classes
`.autocomplete`) adiciona **até 3** deputados; cada coluna mostra **velocímetro** (`Gauge`),
métricas-chave (custo público/ano, gasto CEAP parcial, ausência, divergência do partido, proposições
que viraram lei), **barras de pilares** (`PillarBars compact`) e link "Ver card completo →" (reusa o
`DeputyDetail`). Botão **Limpar** e ✕ por coluna. **Seleção refletida na URL** (`cmp=ids`,
compartilhável e restaurada no reload — reusa o esquema de hash da FEAT-12). Responsivo (1 coluna em
telas estreitas). `tsc --noEmit` strict ok; imagem reconstruída e servida (aba + `cmp` confirmados no
bundle).

## FEAT-11 — Compartilhar/exportar card do deputado como imagem

**Descrição:** gerar uma imagem do card de um deputado para redes sociais.

**Notas técnicas:** render do card para PNG (ex.: `html-to-image`/canvas) + botão de
download/compartilhar.

**Critérios de aceite:** botão gera imagem fiel do card; funciona offline (sem
serviço externo).

**Implementado (2026-06-21):** botão **📷 Salvar imagem** no `DeputyDetail` (ao lado de "Copiar
link"). `lib/shareImage.ts` monta um **card de compartilhamento em SVG** (foto, nome, partido·UF,
score grande colorido pela faixa, barra de score com marcador, 3 métricas-chave — custo público/ano,
ausência, viraram lei — e rodapé "Score dos Políticos · Dados {ano} (parcial) · Team-Geppetto") e o
**rasteriza no cliente** (SVG → `Image` → `canvas` 2× → `toBlob` → download `score-<nome>.png`).
**Sem dependência nova** (alinhado ao ethos do projeto); a foto é embutida como **data URL** (via
`fetch` da `/photos/<id>.jpg` same-origin) para o canvas não ser "tingido". Estado de carregamento
(⏳) + toast de sucesso/erro; *fallback* de iniciais quando não há foto local. `tsc --noEmit` strict
ok; imagem reconstruída e servida (botão confirmado no bundle). ⚠️ A rasterização final depende de
APIs de browser — **validação visual no navegador recomendada**.

## FEAT-12 — Busca com autocomplete + rota por deputado (deep-link)

**Descrição:** busca com sugestões e URL por deputado.

**Notas técnicas:** autocomplete na busca; rota `#/deputado/:id` (hash, compatível
com hospedagem estática) abrindo o card direto; estado dos filtros na URL.

**Critérios de aceite:** sugestões ao digitar; link direto abre o deputado; voltar/
avançar do navegador funcionam.

**Implementado (2026-06-18):** **autocomplete** na busca (`Filters.tsx`) — ao digitar
2+ letras, dropdown com até 7 deputados; clique (ou Enter no 1º) abre o `DeputyDetail`.
`lib/url.ts` (`parseHash`/`buildHash`) sincroniza **filtros + aba + deputado** no hash:
deputado vira `#/deputado/<id>`; filtros não-padrão viram query (`q/party/uf/band/
spectrum/sort/tab`). `App` inicializa do hash, escreve via `history.replaceState` (link
compartilhável sem poluir o histórico) e re-hidrata em `hashchange`. Botão **🔗 Copiar
link** no card do deputado dispara um **toast**. *Ressalva:* usamos `replaceState`, então
o **voltar/avançar** do navegador entre estados internos não foi cabeado (link
compartilhável + restauração no reload funcionam); pode virar um follow-up.

## FEAT-13 — Modo scrollytelling (narrativa guiada)

**Descrição:** ao rolar, uma narrativa conduz pelos maiores gastões/insights,
destacando bolhas e dados conforme a posição.

**Critérios de aceite:** seções de história sincronizadas com o scroll; alternável
com a visão analítica padrão; acessível.

**Implementado (2026-06-28):** nova aba **História** (`components/Storytelling.tsx`, registrada em
`lib/url.ts` e no `App`; filtros ocultos). Layout em duas colunas: **palco sticky** (esquerda) que
atualiza conforme o passo ativo + **coluna de passos** (texto) à direita. O passo ativo é detectado
por **`IntersectionObserver`** (rootMargin centrado na viewport, **sem dependência nova**); passos
inativos esmaecem (respeita `prefers-reduced-motion`). 6 passos derivados **só de dados** (`db` +
`insights`): custo médio por deputado, **maior custo** (clicável → abre o card), custo total/ano +
equivalência em salários mínimos, **mediana do score** (e quantos passam de 950), **deputados com
fornecedor sancionado** e encerramento com **proposições que viraram lei** + CTA para Painel/Rankings/
Metodologia. Números animam (`AnimatedNumber`, re-keyed por passo). **Acessível** (passos são texto
real legível sem JS; palco `aria-hidden`) e **alternável** com as visões analíticas (é só uma aba).
Responsivo (no mobile o palco vira faixa sticky no topo). `tsc --noEmit` strict ok; imagem
reconstruída e servida. Validação real dos fatos: Carlos Veras (maior custo R$ 2,87 M), total
R$ 1,3 bi/ano, mediana 751, 15 sancionados, 411 viraram lei. ⚠️ A sincronização visual ao rolar
depende do browser — **verificação no navegador recomendada**.

## FEAT-14 — Painel com mapa do Brasil (clusters por estado)

**Descrição (pedido):** opção de ativar um **painel com o mapa do Brasil**, onde os
**clusters de bolhas são alocados sobre cada Estado** (UF), mostrando geograficamente
quem mais gasta dinheiro público por região.

**Notas técnicas:**
- **Toggle de visão** no Painel: "Carrossel" ↔ "Mapa do Brasil" (mantendo pódio,
  medalhas, spotlight e callout).
- **Mapa**: usar um **GeoJSON/TopoJSON das UFs** versionado em `data/` (não depende
  de serviço externo, mantendo R$ 0,00 e offline). Renderizar SVG com projeção
  (ex.: `d3-geo` Mercator/`geoEquirectangular`); o d3 já vem transitivamente pelo
  Recharts, mas avaliar `d3-geo` como dep direta vs. pré-projetar os paths no build.
- **Clusters por estado**: posicionar o cluster (circle-packing existente,
  `lib/pack.ts`) **no centroide de cada UF**; tamanho/− do cluster ∝ gasto total do
  estado. Onde houver sobreposição, usar rótulo/leader-line ou um "bee-swarm" leve.
- **Choropleth opcional** de fundo (UF colorida pelo gasto médio/total) para leitura
  rápida, com legenda.
- Reaproveitar `clusterMeta('state', …)`, `paletteColor`, pódio e callout atuais.
- Responsivo: em telas pequenas, cair para lista/carrossel por estado.

**Critérios de aceite:** alternar entre carrossel e mapa; cada UF mostra suas bolhas
(foto + tamanho por custo); hover/click iguais aos do carrossel; sem dependência de
tile server externo; funciona offline e nos dois temas.

**Implementado (2026-06-18):** **silhueta geográfica real** via GeoJSON das 27 UFs
versionado em `data/geo/br-states.geojson` (fonte click_that_hood, simplificado com
Douglas–Peucker p/ ~116 KB, mantendo só `sigla`/`name`), servido estaticamente como o
`database.json` (offline, R$ 0,00) e copiado p/ dev pelo `copy-data.mjs`. Projeção
**equiretangular própria** (lon×cos(latMédia)) e geração de `path` SVG **sem
dependência nova** (sem `d3-geo`). `ClusterBubbleChart.tsx`: toggle **🎠 Carrossel ↔ 🗺️
Mapa**; `BrazilMap` desenha o **choropleth** (cada UF colorida ∝ gasto total) e
posiciona o **cluster de bolhas no centroide** de cada estado, dimensionado para caber
no seu contorno; bordas com `vector-effect: non-scaling-stroke`, rótulo de sigla por UF
e `<title>` por estado. A lógica de bolhas virou o componente reusável `BubbleField` e
o cálculo de clusters/pódio foi extraído p/ `buildClusters`/`topSpenders` (reusados
pelas duas visões). Pódio, medalhas, spotlight e callout funcionam igual no mapa.
Trade-off assumido: em estados pequenos os clusters podem encostar nas bordas/vizinhos
(natural do mapa real) — mitigado pelo spotlight no hover e pela FEAT-15 (maximizar).
Typecheck `tsc` strict e rebuild Docker validados (GeoJSON servido em 200).

## FEAT-15 — Maximizar carrossel/mapa em tela cheia

**Descrição (pedido):** opção de maximizar as seções de carrossel e mapa para uma
visualização melhor das bolhas e dos deputados.

**Implementado (2026-06-18):** botão **⤢ Maximizar / ✕ Fechar** nos controles; em modo
expandido a `.cluster-root` ocupa a viewport (`position: fixed; inset: 0; z-index`), com
o slide do carrossel e o SVG do mapa crescendo (`76vh`/`82vh`); **Esc** fecha. Vale para
as duas visões; pódio, spotlight e callout seguem funcionando.

## FEAT-16 — Mapa: zoom/pan, auto-zoom por estado e modos de cor

**Descrição (pedido):** ao filtrar por um estado, dar **zoom no estado** e mostrar o
cluster inteiro; **botões de zoom-in/zoom-out** no mapa do Brasil completo; uma opção
que mostre **os gastos por estado** e um **heatmap de orientação** (esquerda/centro/
direita/indefinido).

**Implementado (2026-06-18):** o mapa ganhou um grupo SVG transformável
(`translate scale`) controlado por estado `Zoom {k,x,y}` (clamp 1–14). **Botões ＋ / −
/ ⤾** (overlay no canto), **roda do mouse** (zoom no cursor, listener não-passivo) e
**arrastar para mover** (pan via `pointer` na área do mapa, ignorando bolhas para não
quebrar clique/hover). **Auto-zoom**: quando o recorte tem **um único estado** (filtro
de UF), enquadra automaticamente aquele estado (`featureBox` + padding); caso contrário,
volta ao Brasil inteiro. **Toggle de cor 💰 Gasto ↔ 🧭 Orientação**: "Gasto" mantém o
choropleth vermelho ∝ gasto total; "Orientação" colore cada UF pela **orientação
dominante** (cor do espectro, intensidade ∝ participação), com **legenda** própria em
cada modo. Tudo reusa `BubbleField`/pódio/spotlight/callout. Typecheck `tsc` strict e
rebuild Docker validados.

## FEAT-17 — Rodapé com a marca Team-Geppetto (logo + crédito)

**Descrição (pedido):** marca do movimento no rodapé com o crédito
**"Created by Team-Geppetto - 2026"**. (Originalmente incluía o logo do Creative
Commons — removido depois a pedido.)

**Implementado (2026-06-18):** `components/Footer.tsx` renderizado ao fim do `App`,
inicialmente com logo do Creative Commons (SVG inline) + crédito.

**Atualização (2026-06-19):**
- **Creative Commons removido** do rodapé (componente/CSS órfãos limpos).
- **Logo `data/logos/TEAM-GEPPETTO.png`** adicionado ao rodapé como marca do movimento,
  ao lado do crédito **"Created by Team-Geppetto · 2026"** (servido via volume `data/`,
  copiado p/ dev no `copy-data.mjs`).
- Tentei o PNG transparente `team_geppetto_pinochio_transparente.png` como **stamp** no
  topo direito (abaixo do seletor de tema) e **dentro do card da landing**, mas ambos
  foram **removidos a pedido** (não ficaram bons). Esse PNG não é mais referenciado no
  frontend (arquivo permanece em `data/logos/`).
- ⚠️ Os PNGs de logo são grandes (~2 MB) — exibidos pequenos, mas convém otimizar/
  redimensionar no futuro.

## FEAT-18 — Mapa: alternar clusters on/off com cartões agregados por estado

**Descrição (pedido):** no modo Mapa, um botão para **ativar/desativar os clusters**
de deputados. Com os clusters ocultos: em **Gasto**, exibir o **gasto público total e
a quantidade de deputados** por estado; em **Orientação**, exibir o **gasto total por
orientação e a quantidade de deputados**. Melhorias seguintes: cartões legíveis e no
padrão de UI/UX, **ordenados pelo maior gasto**, e manter a **barra de filtros ao
maximizar**.

**Implementado (2026-06-18):** toggle **👥 Clusters ativos/ocultos** na toolbar do
mapa. Com clusters ocultos, cada UF ganha um **cartão HTML sobreposto** (não SVG),
posicionado via `getScreenCTM()` do SVG — **crisp e legível em qualquer nível de
zoom** (ao aproximar, os cartões se separam mantendo a nitidez). Visual no padrão do
app: **glassmorphism** (`--blur-bg` + blur), borda, sombra, tipografia `Space Grotesk`
na sigla e números `tabular-nums`. Conteúdo: **Gasto** → `UF · N dep.` + gasto total;
**Orientação** → `UF · N dep.` + uma linha por orientação (cor do espectro, nº de
deputados e gasto), **ordenada do maior para o menor gasto**; cartões de estados com
maior gasto ficam **por cima** quando se sobrepõem. O container do mapa ganhou
`overflow: hidden` p/ os cartões não vazarem ao arrastar.

**Maximizar + filtros (mesma entrega):** ao **⤢ Maximizar**, a **barra de filtros**
(busca/partido/UF/faixa/orientação/ordenação) agora aparece **fixa no topo** da tela
cheia (sticky, fundo glass), permitindo filtrar — ex.: escolher uma UF e ver o
auto-zoom — sem sair do modo expandido. A `<Filters>` é criada uma vez no `App` e
passada ao chart via prop `filtersSlot` (sem duplicação visível). Typecheck `tsc`
strict e rebuild Docker validados.

---

## FEAT-19 — Aba Metodologia + transparência de período/fontes

**Descrição (pedido):** deixar claro o **período apurado** dos dados; criar uma aba que
detalhe **como tudo funciona** e **quais as fontes**, mostrando que o portal se baseia em
**dados públicos do próprio governo**. Sempre com ética, baseado em dados e fatos, e tudo
claro.

**Implementado (2026-06-18):** nova aba **Metodologia** (`components/Methodology.tsx`,
registrada em `lib/url.ts` e no `App`; filtros ocultos nela). Conteúdo factual, alimentado
pela própria base (`db.summary`/`year`/`generated_at`): como funciona (apartidário, sem
fins lucrativos, só dados públicos, código aberto); **período apurado** explícito — CEAP é
**acumulado do ano-base até a atualização (parcial)**, custo público anual é **projeção/teto**,
votações de 2026, TSE 2022, sanções amostrais; **fontes oficiais com links** (Câmara Dados
Abertos, Portal da Transparência/CGU, TSE Dados Abertos); **fórmula do score** com tetos
reais; **cobertura atual** (513 deputados, 76.910 lançamentos, 499/513 TSE, 4 sanções/3
fornecedores); e **limitações & ética** (jurídico só cobre registro de candidatura → ~0
penalidades é limitação da fonte; sanções amostrais; orientação editorial; benefícios são
tetos). Clareza no resto do app: chip do header "Dados 2026 · parcial (acum. no ano)";
relabels honestos ("Gasto CEAP no ano (parcial)", "Custo público anual (estim.)", carrossel
"custo público anual estimado"). Typecheck `tsc` strict e rebuild Docker validados.

**Ajuste (2026-06-18):** alinhamento dos cards da aba — os dois painéis de 1 coluna
("Como o score" e "Cobertura atual") foram colocados adjacentes para emparelharem na
mesma linha do grid (alturas iguais por `stretch`); os demais seguem em `span-2`.

## FIX-02 — Consistência de período nos cálculos de remuneração

**Descrição:** checagem de consistência apontou inconsistências em `compensation.py`:

- **Média mensal CEAP** usa `ceap_used / 12`, mas os dados são **parciais do ano** (2026,
  jan–jun) → subestima a média (deveria dividir pelos **meses decorridos**).
- **`annual_salary_plus_ceap_used`** e **`annual_max_with_office_and_housing`** somam
  **salário/gabinete/moradia anuais cheios** com **CEAP parcial** → mistura de períodos no
  número rotulado como "anual".

**Observação:** o **score fiscal não é afetado** (usa razões no mesmo período). É um
problema de **rótulo/semântica** dos valores absolutos de dinheiro — mitigado na UI pela
FEAT-19 (rótulos "parcial"/"estimado" + aba Metodologia).

**Decisão de produto pendente:** (a) **projetar** o CEAP para 12 meses
(`ceap_used / meses_decorridos × 12`) e rotular "projeção anual", ou (b) manter tudo **"no
período"** e não chamar de anual. Requer reprocessar `compensation.json` + `database.json`.

**Critérios de aceite:** média mensal dividida pelos meses decorridos; valores "anuais"
coerentes (todos projetados ou todos no período), com rótulos correspondentes; aba
Metodologia atualizada.

**Resolvido (2026-06-18) — opção (a), projeção para 12 meses:** `compensation.py` ganhou
`completed_months()` (meses do ano-base com dados, **descartando o último mês se parcial**
— volume < 50% da mediana dos demais; no recorte atual jan–jun, junho é descartado → 5
meses). A média mensal passou a ser `ceap_completo / meses_completos` (ex.: R$ 54.532 em
vez de R$ 22.721) e o CEAP é **projetado** `ceap_completo / meses × 12` (`ceap.annual_projected`,
+ `ceap.months_considered`). O `estimated_public_cost` agora soma salário + gabinete +
moradia + **CEAP projetado** (`basis: "annual_projection"`,
`annual_salary_plus_ceap_projected`); `year_to_date_reimbursed` continua sendo o acumulado
**parcial** (usado no rótulo "no ano (parcial)"). Schema é aberto (sem mudança); testes
novos (`completed_months`, projeção) — **49 testes passam, ruff limpo**. `compensation.json`
e `database.json` reprocessados; aba Metodologia atualizada. O **score fiscal não muda**
(usa razões no mesmo período).

---

## Redesenho do Score (FEAT-20 / FEAT-21 / FEAT-22)

**Motivação (pedido):** hoje há deputados/partidos gastando muito e ainda assim com
score alto — "todos parecem bons deputados". Precisamos rever o conceito, incluir
análise de proposições (aprovadas × rejeitadas) e métricas de valor para a população.
Enriquecer o score, sempre com ética, baseado em dados e fatos, pensando no bem do povo.

### Diagnóstico — por que o score está inflado

1. **Modelo só de punição a partir de 1000:** sem componente de *mérito*, todo deputado
   começa "perfeito" e só perde pontos → teto colado em 1000 (média ~935).
2. **Pilar fiscal é relativo, não absoluto:** `calculate_fiscal_penalty` só pune quem está
   **acima da média** (`ratio > 1`). Quem gasta muito mas perto da média paga **zero**;
   como todos gastam, a média sobe e vira a régua → **o gasto absoluto fica invisível**.
3. **Pilares zerados/curtos:** jurídico = 0 (limitação da fonte) e os demais costumam ser
   pequenos → todos colados perto de 1000.
4. **Sem produção legislativa:** contamos proposições/eventos/discursos, mas não o
   **desfecho** (aprovada/rejeitada/virou lei) nem **eficiência de custo** (custo por entrega).

### Conceito proposto — de "punir desvios" para "custo × entrega para a sociedade"

Um deputado caro só deveria pontuar alto se entregar valor; caro e improdutivo deve cair.
Eixos:

| Eixo | Mede | Sinal | Dados |
| --- | --- | --- | --- |
| Custo ao contribuinte (absoluto) | custo público anual projetado vs. mediana e vs. salário mínimo | − / contexto | já temos |
| Produção legislativa | proposições de autoria **aprovadas/viram norma** vs. arquivadas; relatorias | + | novo ETL |
| Eficiência (custo ÷ entrega) | custo público por proposição aprovada / por atividade | +/− | parcial |
| Presença & coerência | faltas, divergência do bloco | − | já temos |
| Risco | fornecedor sancionado, jurídico | − | já temos |
| Tema/impacto ("benéfico ao povo") | tema das proposições; se **aumenta/reduz privilégio/gasto próprio** | editorial | novo ETL + rubrica |

Mudanças de modelo: tornar o **fiscal absoluto**; adicionar **mérito**; **normalizar por
percentil** entre pares (espalha a distribuição em vez de empilhar ~935); **pesos
transparentes e configuráveis**, documentados na aba Metodologia.

### Ética — sobre "benéfico ou não"

É juízo de valor; o portal **não decide sozinho** "bom/ruim" (risco de viés/partidarismo).
Abordagem: **fatos primeiro** (classificar por tema usando `codTema`/tema da API da Câmara;
taxa de aprovação por tema), sinais **objetivos** de interesse público × próprio (ex.:
proposições que **aumentam benefícios/privilégios dos parlamentares** vs. as que cortam), e
qualquer camada de "impacto/benefício" fica **editorial, versionada, com critério público,
separada dos fatos** (se usar IA, com disclosure e sem alucinar números).

## FEAT-20 — Score Fase 1: custo absoluto + eficiência + normalização (sem novo ETL)

**Descrição:** recalibrar o score com os dados que já temos, eliminando o "todos parecem
ótimos".

**Notas técnicas:**
- Tornar o componente fiscal **absoluto** (peso do custo público real, além do desvio
  relativo) — ex.: comparar custo público anual projetado à mediana e a múltiplos do
  salário mínimo.
- Adicionar eixo de **eficiência/produção** com `performance.json` (proposições, eventos,
  discursos, comissões, `peer_averages`, `productivity_index`).
- **Normalizar por percentil** entre pares para espalhar a distribuição.
- Decidir o modelo: manter "1000 − penalidades" com fiscal absoluto + mérito, **ou** migrar
  para **score composto normalizado** (recomendado). Pesos **configuráveis** e expostos na
  Metodologia.

**Critérios de aceite:** distribuição de score espalhada (não mais empilhada ~935); deputados
caros e improdutivos caem; pesos e fórmula documentados na aba Metodologia; score fiscal
deixa de ignorar gasto absoluto.

**Implementado (2026-06-18):** mantida a estrutura "1000 − deduções" (não quebra
PillarBars/rankings), com pilares novos **normalizados por percentil**: **Custo ao
contribuinte** (250, percentil do custo público absoluto), **Baixa produção** (200,
percentil invertido do índice de produtividade), **Faltas** (120), **Incoerência** (80),
**Risco jurídico** (150), **Fornecedor sancionado** (100). `percentile_ranks()` (mid-rank),
`calculate_cost_penalty/productivity_penalty/sanction_penalty`; `build_deputy_records` faz
2 passadas (distribuições → percentis → deduções). Pesos = constantes configuráveis;
documentado na aba Metodologia. **Resultado:** distribuição passou de ~935 empilhado para
**min 537 · mediana 753 · máx 990** (caro+improdutivo cai). 50 testes passam, ruff limpo;
`database.json` reprocessado. (DATABASE_VERSION → 0.3.0.)

## FEAT-21 — Score Fase 2: desfecho de proposições (novo ETL)

**Descrição:** medir o que o deputado de fato produz e o que vira norma.

**Notas técnicas:**
- Novo ETL: para as proposições de autoria, buscar **status/tramitação** (`/proposicoes/{id}`,
  `/proposicoes/{id}/tramitacoes`) e/ou ligar **votações → proposição → desfecho**
  (aprovada/rejeitada/arquivada/transformada em norma); capturar **tema** (`codTema`/tema).
- Novo artefato (ex.: `legislative_output.json`) + schema; pilar de **produção legislativa**
  no `build_database` (taxa de aprovação, leis, relatorias) e **eficiência custo ÷ entrega**.
- Respeitar limites de rate da API (paginação/backoff já existentes em `camara.py`).

**Critérios de aceite:** por deputado, nº de proposições por desfecho e por tema; pilar de
produção/eficiência integrado ao score; testes com fixtures.

**Implementado (2026-06-18):** `legislative.py` usa os **arquivos em massa** de Dados
Abertos (eficiente — 2 arquivos/ano em vez de 1 chamada/proposição): `proposicoes-<ano>`
(tipo, `ultimoStatus.descricaoSituacao`, `keywords`) + `proposicoesAutores-<ano>`
(autoria). Agrega a **legislatura 2023–2026** (ano corrente sozinho fica quase tudo
"tramitando"). Por deputado: `authored_substantive`, `became_law`, `archived`, `rejected`,
`withdrawn`, `pending`, `top_themes` e `output_index` (volume + bônus ×10 por virar lei).
`classify_outcome` mapeia a situação; só conta **proponente principal** e tipos
substantivos (PL/PLP/PEC/…). Wired: `scripts/extract_legislation.py`, `[project.scripts]
extract-legislation`, `run_pipeline` (graceful se a rede falhar), schema
`legislative.schema.json`. O `build_database` passou a basear o **pilar de produção** no
`output_index` (percentil) quando há dados (`production_basis: legislative_output`), com
fallback ao índice de atividade. Frontend: seção **"Produção legislativa"** no card do
deputado + Metodologia atualizada. **Execução real (2023–2026): 506/513 com produção, 409
proposições viraram lei**; score segue espalhado (min 531 · mediana 751 · máx 987). 53
testes, ruff limpo; `database.json` reprocessado.

## FEAT-22 — Score Fase 3: camada de tema/impacto ("benefício ao povo")

**Descrição:** leitura de impacto/benefício, de forma ética e transparente.

**Notas técnicas:**
- Rubrica **pública e versionada** de temas/sinais (ex.: saúde/educação/transparência;
  proposições que aumentam vs. reduzem privilégio/gasto público próprio).
- Camada interpretativa **opcional**, possivelmente assistida por IA, **sempre rotulada como
  editorial**, separada dos fatos; números factuais vêm dos dados (sem alucinação).

**Critérios de aceite:** classificação por tema exibida; sinais factuais de interesse
público × próprio; camada editorial claramente separada e documentada; apartidária.

**Implementado (2026-06-18):** o ETL `legislative.py` passou a capturar os **temas oficiais**
da Câmara (`proposicoesTemas-<ano>.json`, campo `tema`/`codTema`) — `fetch_year` virou
3-tupla (proposições, autores, temas). Por deputado, `legislative.themes` traz os temas
oficiais com contagem (fato) e `top_themes` os principais. **Camada editorial** no frontend
(`lib/themeAreas.ts`, versionada): agrupa os temas oficiais em **áreas de interesse público**
(Social, Direitos & Justiça, Segurança, Econômico, Infraestrutura, Meio ambiente, Gestão
pública) por palavra-chave, com disclaimer; o card do deputado mostra os **temas (oficiais)**
e a **área predominante (editorial)**. **Decisão ética (documentada na Metodologia):** o portal
**não rotula automaticamente "benéfico/maléfico"** (evita viés) — a camada de tema/impacto é
**informativa e fica fora do score**; números sempre vêm dos dados; eventual IA futura seria
rotulada como editorial e limitada a texto. Re-extração 2023–2026 com temas; 53 testes, ruff
limpo; `database.json` reprocessado.

---

## FEAT-23 — Sinal factual de "interesse próprio"

**Descrição:** complementar a Fase 3 (FEAT-22) com um sinal **factual e versionado** de
proposições que tratam de **remuneração/privilégio do próprio Legislativo** (ex.: subsídio,
verbas, imunidade, foro, regras de cota), para dar transparência ao "interesse público ×
próprio" que o usuário pediu.

**Notas técnicas:**
- Rubrica **pública e versionada** (lista de termos/temas), aplicada sobre `ementa`/`keywords`/
  tema das proposições já coletadas em `legislative.py`.
- **Informativo**: exibido no card (ex.: "N proposições sobre remuneração/privilégio
  parlamentar"); **não entra no score** (juízo de valor fica fora do número).
- Apartidário; critério explícito e auditável.

**Critérios de aceite:** contagem factual por deputado exibida e documentada na Metodologia;
rubrica versionada; sem impacto no score.

**Implementado (2026-06-21):** rubrica **pública e versionada** em `self_interest.py`
(`PRIVILEGE_TERMS` × `PARLIAMENTARY_TERMS`, normalização sem acento; `matches_self_interest`). Para
reduzir falsos positivos, exige **co-ocorrência** de termo de privilégio + termo parlamentar (ex.:
"subsídio agrícola" não conta). `legislative.py` passou a capturar `ementa`+`keywords` por proposição
e agrega **`self_interest_count`** por deputado (só proponente principal, tipos substantivos); a
rubrica vai no payload (`self_interest_rubric`) para auditoria. **Fora do score** — apenas exibido.
Card do deputado mostra "⚖️ Sobre remuneração/privilégio parlamentar: N (tema factual, fora do
score)"; Metodologia explica que mede o **tema** (inclui ampliar **e** reduzir privilégios), não a
intenção. **Execução real (2023–2026): 44 deputados com ≥1, 65 proposições** (conservador).
Schema atualizado; **8 testes novos** (rubrica + agregação) — 74 no total, ruff limpo, tsc strict.
`database.json` remontado e servido. **Bônus de robustez:** `fetch_year` ganhou **retry/backoff** e
**gzip** (`Accept-Encoding: gzip`) — os arquivos em massa (100+ MB) truncavam (`IncompleteRead`); com
gzip a extração caiu de falha para **~48s**.

## FEAT-24 — Produção "sem dado" tratada como neutra

**Descrição:** hoje, deputados sem registro de autoria na base da legislatura (ex.: suplentes
que assumiram recentemente — ~7 dos 513) recebem **penalidade máxima de produção**, o que é
injusto (é falta de dado, não baixa produção).

**Notas técnicas:**
- Em `build_database`, ao usar `legislative_output`, distinguir **"sem dado"** de **"produção
  zero"**: quem não tem registro deve ser **neutro** (sem penalidade de produção) — como já é
  feito no fallback de produtividade (`None` → 0).
- Considerar tempo de mandato/posse para normalizar (futuro).

**Critérios de aceite:** suplentes recentes sem autoria não levam penalidade máxima de
produção; comportamento documentado; testes.

**Implementado (2026-06-21):** em `build_database.build_deputy_records`, ao usar
`legislative_output`, deputados **sem registro** no `legislative.json` (presença = dado)
ficam **fora da distribuição de percentil** → `productivity_percentile = None` →
`calculate_productivity_penalty(None) = 0` (neutro), em vez do antigo `output_index = 0` que os
jogava no fundo da régua (penalidade ~máxima). Distinção limpa confirmada nos dados: os **7
deputados sem registro** (suplentes recém-empossados: Sérgio Brito, André Abdon, Robério
Monteiro, Marcelo Nilo, Vavá, Glaycon Franco, Valdir Trindade) saíram de **prod_pen 199 → 0**
(+199 de integridade cada; ex.: Sérgio Brito 753 → 952), e **nenhum** registro existente tem
`output_index 0` (logo "produção zero" real continuaria penalizada). Teste novo
(`test_missing_legislative_record_is_neutral_not_max_penalty`): **55 testes, ruff limpo**.
`database.json` remontado (servido ao vivo pelo container, sem rebuild). Distribuição praticamente
inalterada (mediana 751).

## FEAT-25 — Aba/painel de rankings

**Descrição:** o `database.json` já traz vários `rankings` (maiores gastões, maior custo,
menor produção, viraram lei via produção, maior penalidade, maior ausência, etc.), mas o
frontend não os expõe diretamente.

**Notas técnicas:**
- Nova aba/seção que lista os rankings já gerados (top N), com link para o card do deputado
  (reaproveita deep-link FEAT-12) e os rótulos honestos de período/estimativa.
- Reutiliza `db.rankings` — sem novo ETL.

**Critérios de aceite:** rankings navegáveis no frontend; clique abre o deputado; rótulos
claros de período; respeita o tema.

**Implementado (2026-06-21):** nova aba **Rankings** (`components/Rankings.tsx`, registrada em
`lib/url.ts` e no `App`; filtros ocultos nela, como na Metodologia). **7 boards** com o top 10 cada,
**sem novo ETL**: 6 lidos direto de `db.rankings` (maiores gastos CEAP, gastos no recesso, menor
integridade, maiores penalidades totais, maiores ausências, maior divergência do partido) + 1
**derivado de `db.deputies`** ("mais proposições viraram lei", `legislative.became_law` desc). Cada
linha tem posição (ouro no 1º), foto (`Avatar`, local→remoto→placeholder), nome, partido·UF e a
métrica destacada; **clique abre o card** via `onSelect` (reusa o deep-link FEAT-12). Cabeçalho com
**rótulos honestos de período** (gastos/recesso parciais do ano-base, votações do ano, produção
2023–2026) e aviso de que os rankings são sobre os 513 (não seguem os filtros). `tsc --noEmit` strict
ok; imagem reconstruída e servida (aba e CSS confirmados no bundle).

---

## FIX-03 — Card do deputado abria atrás do cluster maximizado

**Descrição (bug):** ao **⤢ Maximizar** o painel de bolhas e clicar na foto de um deputado, o
card (`DeputyDetail`) abria **em segundo plano**, atrás da tela cheia, em vez de no plano do modo
maximizado.

**Causa:** o `DeputyDetail` é renderizado como irmão do gráfico no `App`, no contexto de
empilhamento raiz. O overlay tinha `z-index: 50`, enquanto o `.cluster-root.expanded` tem
`z-index: 1000`. Como a regra `.panel:has(.cluster-root.expanded)` já remove o `backdrop-filter`
do painel (para o `position: fixed` escapar), ambos competem na mesma camada raiz → 50 < 1000
colocava o card atrás.

**Resolvido (2026-06-21):** `.overlay` elevado para **`z-index: 1500`** em `index.css` — acima do
cluster maximizado (1000) e abaixo dos toasts (2000), para o toast "🔗 Copiar link" seguir visível
sobre o card. `tsc --noEmit` strict ok; imagem `frontend` reconstruída e container recriado; CSS
servido confirmado (`z-index:1500`).

## FIX-04 — Valores do carrossel estouravam a formatação (auto-fit)

**Descrição (pedido):** no carrossel do cluster de gastos, o texto com os valores (soma de
deputados e gasto) no painel à direita devia **ajustar-se automaticamente**, evitando ficar fora
de formatação.

**Causa:** em `.cluster-stats`, os valores (`.stat-num`) usavam `font-size: clamp(1.5rem … 2.3rem)`
com `overflow-wrap: anywhere` num painel estreito (`clamp(132px, 20%, 200px)`) → valores longos
(custo público alto, contagens grandes) quebravam em várias linhas ou transbordavam.

**Resolvido (2026-06-21):** novo componente **`components/FitText.tsx`** que mantém o conteúdo em
**uma linha** e o **escala** para caber na largura disponível. Usa `transform: scale()` (visual, não
altera o box de layout → não retroalimenta o `ResizeObserver`, evitando laço); só encolhe, nunca
passa do tamanho-base do CSS; reage à largura do painel **e** ao número animado (`ResizeObserver` no
container e no conteúdo). Aplicado aos dois valores do painel; `.stat-num` passou a `white-space:
nowrap`. `tsc --noEmit` strict ok; imagem `frontend` reconstruída e servida (bundle com o `FitText`
confirmado).

**Critérios de aceite:** valores sempre em uma linha, reduzidos para caber no painel; sem quebra/
overflow ao trocar de cluster, redimensionar a janela ou maximizar; respeita o tema.

## FIX-05 — Portal client: retry em `OSError` (broken pipe derrubava a varredura)

**Descrição (bug):** durante a varredura completa de sanções (FEAT-28), uma conexão derrubada no
meio da leitura levantava **`BrokenPipeError: [Errno 32] Broken pipe`**. O `request_json` do
`portal_transparencia.py` só tratava `HTTPError`, `TimeoutError` e `URLError` — `BrokenPipeError`
(um `OSError`) **escapava**, não virava `PortalTransparenciaError`, não era tratado por fornecedor e
**derrubava o ciclo inteiro** do `extract_sanctions.py`. (Só não foi fatal porque o loop do
`sweep_sanctions.sh` retomava do checkpoint no ciclo seguinte.)

**Resolvido (2026-06-22):** o `except (TimeoutError, URLError)` virou **`except (OSError, URLError)`**
— passa a cobrir `BrokenPipeError`/`ConnectionResetError`/`TimeoutError` (todos `OSError`), que agora
são **retentados** com backoff como qualquer erro transitório. Teste novo
(`test_portal_client_retries_on_broken_pipe_then_succeeds`) — 75 testes, ruff limpo. Aplicado ao
container `sanctions` em execução via **restart** (código volume-montado; retomou do checkpoint, ~2150
de 14.318, sem perda).

**Também (operacional):** fuso do `worker` alterado de `America/Sao_Paulo` para **`Asia/Dubai`**
(`TZ` + `--tz Asia/Dubai` no `docker-compose.yml`); o cron diário passou a ser **02:00 Asia/Dubai**
(próximo run `2026-06-23T02:00:00+04:00`).

---

## FEAT-26 — CI/CD local: worker com cron diário para atualizar `data/`

**Descrição (pedido):** enquanto o desenvolvimento roda em **ambiente controlado** (sem deploy
público), automatizar a **atualização diária dos dados** com um **container worker** dedicado às
tarefas de atualização — em vez de rodar o pipeline à mão. O deploy público fica para depois
(FEAT-27).

**Contexto:** hoje o `run_pipeline.py` orquestra todas as etapas e escreve em `data/`, que o
serviço `frontend` (nginx) serve por **volume ao vivo** (`./data:/usr/share/nginx/html/data:ro`).
Falta apenas o **agendador** que dispara o pipeline sozinho.

**Notas técnicas (proposta):**
- **Novo serviço `worker`** no `docker-compose.yml`, reutilizando a imagem do serviço `app`
  (mesmo `Dockerfile`/`PYTHONPATH`), com `./data` montado **read-write** e o `./` montado para os
  scripts. Mantém o alvo **R$ 0,00** (tudo local).
- **Agendador dentro do container** (sem depender do cron do host, p/ portabilidade):
  - opção A — **`supercronic`** (cron-friendly p/ containers, loga em stdout, respeita `TZ`);
  - opção B — um **loop Python** simples (`schedule`/`time`) no `worker`;
  - opção C — **`ofelia`** (agendador Docker que dispara `docker compose run`).
  Preferência: **A (`supercronic`)** — simples, observável e sem novas deps Python.
- **Cron**: `0 2 * * *` em **`TZ=America/Sao_Paulo`** (02:00 BRT). A janela 00–06h também é a ideal
  p/ as sanções (700 req/min) — ver item de sanções completas.
- **Comando**: `python scripts/run_pipeline.py` (full) ou `--use-existing` p/ reaproveitar
  intermediários; **escrita atômica** (gerar em tmp e `os.replace`) para o frontend nunca ler um
  `database.json` pela metade. O `io.write_json` já é determinístico; avaliar mover p/ escrita
  atômica.
- **Segredos** via `.env` (`PORTAL_TRANSPARENCIA_API_KEY`), **não commitado** (já há `.dockerignore`
  p/ `credential.txt`); o `worker` recebe via `env_file`.
- **Resiliência/observabilidade**: cada etapa já é graciosa (uma fonte que falha não derruba o run);
  adicionar **log com timestamp** por execução (ex.: `data/cache/pipeline_<data>.log`) e, opcional,
  um `data/last_run.json` (status + timestamp) que a aba Metodologia/Header possa exibir.
- **Retomada incremental** das sanções (varredura longa) aproveitando o cache, para o run diário não
  reprocessar tudo.
- ⚠️ Como é **ambiente controlado**, não publica nada para fora; o frontend local reflete os novos
  dados no próximo carregamento (volume ao vivo).

**Critérios de aceite:** subir o `worker` com `docker compose up -d worker` faz o pipeline rodar
**diariamente às 02:00 BRT** atualizando `data/`; execução manual sob demanda
(`docker compose run --rm worker python scripts/run_pipeline.py`) funciona; escrita atômica (sem
estado parcial visível ao frontend); segredos via `.env`; log por execução; documentado no
`README.md`.

**Implementado (2026-06-21):** serviço **`worker`** no `docker-compose.yml` (reusa a imagem do
`app`, `./` montado RW → `data/` ao vivo, `TZ=America/Sao_Paulo`, `PORTAL_TRANSPARENCIA_API_KEY` via
`${...}`/`.env`, `restart: unless-stopped`). Agendador em **`poligrafo_politico/worker.py`** —
**Python puro, sem novas deps**: `next_run()` (próxima ocorrência diária, testada), `parse_at`,
`load_tz` (IANA com **fallback UTC-3** p/ imagem slim sem tzdata; Brasil sem DST desde 2019) e
`run_pipeline_once()` (subprocesso isolado → **log por execução** em `data/cache/pipeline_<ts>.log`
+ resumo em **`data/last_run.json`** com status/return_code/início/fim/duração). Modo `--once`
(roda e sai) e modo agendado (loop `sleep` até o horário). **Escrita atômica** movida para
`io.write_json` (tempfile no mesmo dir + `fsync` + `os.replace`) — o frontend nunca lê JSON pela
metade. `scripts/worker.py` + entrypoint `worker` no `pyproject`. **`.env.example`** criado;
`.gitignore` ganhou `!.env.example` e ignora `data/last_run.json`/`data/cache/`. **Validado em
container**: `--once -- --use-existing` rodou offline em 1s (`status ok`, log + `last_run.json` em
UTC-3); modo agendado calculou o próximo run para `2026-06-22T02:00:00-03:00`; sem lixo `.tmp`.
**Testes novos** (`test_io.py` atômico + `test_worker.py` agendamento/run) — **64 testes, ruff
limpo**. README documentado. **No ar (2026-06-21):** subido com `docker compose up -d worker`
(`restart: unless-stopped`); agendado para o run diário das 02:00 BRT.

> **Decisão pendente (opcional):** o run diário roda o pipeline **completo** (inclui a extração de
> despesas, pesada). Avaliar trocar o `command` do `worker` para `--at 02:00 -- --use-existing`
> (refresh incremental) caso o full diário seja desnecessário.

## FEAT-27 — Deploy do frontend em Cloudflare Pages (adiado)

**Descrição (decisão de produto, 2026-06-21):** o deploy público em **Cloudflare Pages** será feito
**somente após** o portal estar **maduro, com todas as features necessárias implementadas e
testadas**. Até lá, o desenvolvimento segue em **ambiente controlado** (Docker local), e a
automação de dados fica a cargo do worker local (FEAT-26).

**Notas técnicas (para quando for retomado):**
- **Build** do frontend (Vite) → publicar `frontend/dist/` + os artefatos de `data/` (database,
  geo, insights, fotos/logos) como **estáticos**. Avaliar tamanho (`expenses.json` 53 MB **não** vai
  para o bundle público — só o que o frontend consome).
- **Publicação**: `wrangler pages deploy` (ou integração Git da Cloudflare Pages); **segredos via CI
  secrets** (nunca no repo).
- **Dados**: decidir a estratégia de publicação do `data/` (ex.: Pages assets vs. R2/CDN) e a
  cadência de atualização (o worker local gera; um passo publica). Manter o alvo de **custo baixo**
  (free tier).
- **Pré-requisitos**: portal maduro/testado (esta feature **não inicia** antes disso); idealmente
  validação automática dos `data/*.json` contra os `schemas/*.schema.json` antes de publicar.

**Critérios de aceite (futuros):** portal acessível em URL pública (Cloudflare Pages), servindo o
`database.json` e demais artefatos; segredos fora do repo; processo de atualização documentado;
custo dentro do free tier.

---

## FEAT-28 — Sanções completas com retomada incremental

**Descrição:** a varredura de sanções (CEIS/CNEP/CEPIM) cobre **todos os ~14.318 fornecedores** das
despesas e leva horas (a API é *latency-bound*, ~13–25 forn./min). Precisa ser **resumível** —
inclusive entre execuções (janela de madrugada) — sem reconsultar quem já foi feito.

**Notas técnicas:**
- **Checkpoint append-only** `data/cache/sanctions/progress.jsonl` (uma linha JSON por fornecedor
  consultado com sucesso; `fsync` por linha → durável). `load_progress` tolera a última linha
  truncada (escrita interrompida).
- `extract_sanctions_incremental(client, ids, progress_path, max_seconds=…)` pula o que já está no
  checkpoint, grava cada sucesso, e respeita um **orçamento de tempo** (para e retoma depois).
  Falhas de fornecedor **não** são gravadas → reconsultadas no próximo run (curam transitórios).
- `build_payload_from_progress` monta o `sanctions.json` com `status: partial` (incompleto) ou `ok`
  (completo) + `queried_supplier_count`. Schema atualizado (`status` enum, `queried_supplier_count`).
- CLI: `--progress`, `--max-seconds`, `--restart`. `run_pipeline` usa a mesma engine e expõe
  `--sanctions-max-seconds`.

**Critérios de aceite:** varredura retomável (reexecução pula os já feitos); orçamento de tempo
para/retoma; `sanctions.json` `partial`→`ok`; falhas reconsultadas; testes; documentado no README.

**Em curso (2026-06-21):** engine implementada e **validada end-to-end** contra a API real (run 1
consulta; run 2 pula do checkpoint). Varredura completa rodando no **container dedicado `sanctions`**
(`docker-compose`, profile `sweep`, `restart: unless-stopped`, `scripts/sweep_sanctions.sh` em ciclos
de 30 min refrescando `sanctions.json`) — sobrevive a logout/reinício do Docker; retoma do checkpoint
(validado: parou em 146 no host e o container continuou de 146). Chave via `.env`. O worker passou a
rodar `--use-existing` (evita colisão e o run diário pesado). **5 testes novos**
(`test_extract_sanctions.py`) — 69 no total, ruff limpo. Falta apenas a passada completa terminar
(horas) → `status: ok`.

---

## FEAT-29 — Pilar jurídico real (risco atual)

**Descrição:** o pilar jurídico hoje usa o `consulta_cand` do TSE (registro de candidatura 2022), que
**não revela risco atual** de quem já está no mandato (todos os eleitos estavam "APTO"). Integrar uma
**fonte de risco atual**: inelegibilidades/processos do TSE, **condenações em órgão colegiado**
(critério Ficha Limpa), ações no **CNJ**, e **contas de campanha rejeitadas**.

**Notas técnicas:** avaliar fontes/APIs (TSE Dados Abertos de prestação de contas e processos; CNJ;
DivulgaCand). Novo `legal_analysis` que cruza por nome civil normalizado + UF; manter *skip*
gracioso. ⚠️ disponibilidade/estabilidade das fontes a pesquisar (algumas exigem scraping/captcha).

**Critérios de aceite:** penalidade jurídica reflete risco atual (não só registro); fonte
documentada na Metodologia com período/limitações; testes com fixtures; sem hit a APIs nos testes.

**Spike de viabilidade (2026-06-21):** probadas as fontes candidatas a partir deste ambiente:
- **CNJ CNCIAI** (Cadastro Nacional de Condenações por Improbidade + Inelegibilidade — LC 64/90 e
  Ficha Limpa LC 135) — **é a fonte autoritativa de risco atual**. A consulta pública
  (`consultar_requerido.php`) responde **HTTP 200**, mas o formulário é `POST` protegido por
  **reCAPTCHA** → **não automatizável de forma gratuita** (exigiria solver/captcha ou API paga de
  terceiros, ex.: Infosimples — fora do alvo R$ 0,00).
- **TSE Dados Abertos** (`dadosabertos.tse.jus.br`) responde 200, mas os **arquivos em massa** (zip de
  `consulta_cand`/`prestacao_contas`) estão em **`cdn.tse.jus.br` → HTTP 403 neste ambiente** (mesma
  limitação já conhecida da FEAT-21: só baixa em IP residencial ou via arquivo local).
- **Prestação de contas rejeitadas** é sinal **indireto/fraco** e a base não expõe diretamente a
  coluna de *julgamento* das contas (dado disperso) — baixo custo-benefício.

**Atualização (2026-06-28) — TSE desbloqueado de IP BR:** o 403 do `cdn.tse.jus.br` era
**geobloqueio**. De uma rede **brasileira**, `consulta_cand` e **`prestacao_contas`** baixam **200**
(validado). Isso *parecia* reabrir a FEAT-29 pela via de contas rejeitadas — mas o spike de dados
reais abaixo mostrou que **esse caminho é vazio em bulk**. A fonte **autoritativa** (CNJ CNCIAI,
condenações) **segue bloqueada por reCAPTCHA**.

**Spike de dados reais 2022 (2026-06-28) — o caminho de "contas rejeitadas" é um beco sem saída em
bulk:** baixados e inspecionados os arquivos do TSE de IP brasileiro:
- A **prestação de contas** de candidatos é **390 MB de transações** (receitas/despesas) e **não tem
  coluna de "aprovada/rejeitada"**. O **julgamento das contas** só existe na **API DivulgaCandContas**
  (consulta **per-candidato**, frágil/não documentada) — **não em bulk**. Logo, "contas rejeitadas via
  TSE" **não é automatizável de graça** como se imaginava (exigiria scraping per-candidato, sinal
  indireto).
- O único sinal jurídico que **existe** no `consulta_cand` é a **situação da candidatura
  (APTO/INAPTO)**, e ele **praticamente não se aplica aos deputados em exercício**: dos eleitos a Dep.
  Federal em 2022, **1.024 APTO × 2 INAPTO** — e os INAPTO (ex.: **Deltan Dallagnol**, cassado por
  inelegibilidade) **foram removidos**, então **os 513 atuais são todos APTO**. Confirma a limitação que
  o `legal_analysis` já tinha encontrado.

**Conclusão (revisada):** a Opção 1 (jurídico para **deputados em exercício** via TSE) é **vazia** — o
desbloqueio do CDN do TSE **não resolve** o risco atual de quem está no mandato. **Mas o mesmo dado
APTO/INAPTO é valioso na camada eleitoral**: por candidato, a elegibilidade é o sinal jurídico que faz
sentido para o eleitor de 2026 ("este candidato está INAPTO/inelegível?") — de graça, automatizável,
sem captcha. O caso Deltan prova que o sinal funciona; ele só "some" entre os atuais porque foi cassado.

**Recomendação:** **não perseguir mais a Opção 1.** Levar o sinal de **elegibilidade (APTO/INAPTO)
para a Fase 2 da FEAT-04** (camada eleitoral por cargo/UF), onde o jurídico entra no lugar certo (por
candidato), em vez de gastar esforço numa fonte que os dados mostram ser vazia para o mandato atual.
*Pendência:* validar onde está a flag de elegibilidade no `consulta_cand` e prototipar com 2022 (2026
sai só em ago/2026). **Decisão de produto em aberto** (ver `ULTIMO_CHAT.txt`): seguir para a Opção 2
levando a elegibilidade **ou** ainda tentar a Opção 1 via DivulgaCandContas (per-candidato, frágil).

**Caminhos (revisados):**
- ~~**(a) Contas de campanha rejeitadas via TSE**~~ — **❌ inviável em bulk** (spike 2026-06-28): o
  julgamento das contas não está nos arquivos em massa, só na API DivulgaCandContas per-candidato
  (frágil/indireta). Descartado como "1º incremento grátis".
- **(a′) Elegibilidade APTO/INAPTO por candidato** — ⭐ **agora o melhor caminho**, mas **dentro da
  FEAT-04 Fase 2** (camada eleitoral), não para os deputados em exercício.
- **(b) Lista "ficha suja" curada/versionada** (CNCIAI manual) — complementa, para condenações.
- **(c) API paga** (ex.: Infosimples/CNJ) — automatiza o CNCIAI, mas tem **custo**.
- ⚠️ Ressalva metodológica: contas rejeitadas/aprovadas-com-ressalva são sinais **indiretos** de risco
  (não são condenação) — rotular com cuidado, fora ou com peso pequeno no score.

## FEAT-30 — Camada de IA: sumarização temática + "Discurso × Prática"

**Descrição:** camada de IA para **sumarização temática** (proposições/discursos) e o painel
**"Discurso × Prática"** — cruzar o que o deputado **diz** (discursos) com o que **vota/faz**.

**Notas técnicas:** usar os modelos Claude mais recentes (ver `/claude-api`); fronteira **fato ×
editorial** explícita (números vêm dos dados; IA limitada a texto, com disclosure); custo/cota a
considerar (sai do alvo R$ 0,00 — avaliar). Saída versionada/auditável, separada do score.

**Critérios de aceite:** painel discurso × prática no card/perfil; sumarização rotulada como
editorial/IA; sem alucinar números; documentado na Metodologia.

## FEAT-31 — Cruzamento de votos com frentes parlamentares

**Descrição:** cruzar os votos com a **cartilha de frentes parlamentares** (ex.: bancada ruralista,
evangélica, etc.) para revelar alinhamentos temáticos.

**Notas técnicas:** obter a composição das frentes (API da Câmara `/frentes` + membros); agregar
votos por frente; exibir alinhamento. Editorial onde a classificação da frente for interpretativa.

**Critérios de aceite:** por deputado, alinhamento com frentes que integra; fonte/critério
documentados; apartidário.

**Implementado (2026-06-22):** novo ETL `frentes.py` — `extract_frentes` busca, em paralelo,
`/deputados/{id}/frentes` por deputado (513 chamadas; ⚠️ o endpoint **não aceita `itens`** → sem
parâmetros de paginação) e `build_payload` monta **catálogo `id→título`** + por deputado
**contagem + ids** (`frentes.json`, ~2 MB, auditável). **Decisão de escopo:** frentes são
**autodeclaradas e numerosas** (mediana **208**, máx 906 por deputado) — listar 200+ títulos no card
é UX ruim e a lista cheia inflava o `database.json` (+2,4 MB). Então o `database.json` guarda só
**`frentes_count`** (compacto); a lista completa fica no `frentes.json`. Card mostra "🤝 Frentes
parlamentares que integra: N (factual, fora do score)" + nota na Metodologia (fonte, apartidário,
fora do score). `run_pipeline` integra (graceful); schema + `scripts/extract_frentes.py` + entrypoint
`extract-frentes`; **2 testes novos** — 79 no total, ruff limpo, tsc strict. Execução real: **1230
frentes** no catálogo, 513 deputados. **Cruzamento voto×frente** não foi feito: frentes **não
publicam orientação de voto** (diferente dos partidos), então seria editorial/interpretativo — fica
para um eventual incremento futuro.

## FEAT-32 — Extrator de emendas parlamentares

**Descrição:** novo ETL para **emendas parlamentares** (impositivas/individuais) por deputado —
valor destinado, área e execução — um eixo de "para onde vai o dinheiro" complementar à CEAP.

**Notas técnicas:** fontes — Portal da Transparência / SIOP / Câmara. Novo artefato + schema; avaliar
entrada no score (ou apenas informativo, como tema/impacto). Respeitar rate limits.

**Critérios de aceite:** emendas por deputado (valor/área/execução); artefato + schema + testes;
exibido no card com rótulos honestos de período.

**Implementado (2026-06-22):** novo ETL `emendas.py` — Portal da Transparência
(`/api-de-dados/emendas`), pagina o ano todo (`fetch_all_emendas`), filtra **Emenda Individual** e
agrega por deputado **casando por nome normalizado** (sem acento/maiúsculas, descartando anotações
"(EX-PARLAMENTAR …)"). Por deputado: contagem, valores (empenhado/liquidado/pago, parser BR
`8.000,00`→float) e **top funções** (áreas). `database.json` guarda um resumo compacto por deputado
(`emendas.{count, valor_empenhado, valor_pago, top_funcoes}`) + `emendas_year`; lista detalhada em
`emendas.json`. Card mostra "Emendas individuais (2025): quantidade/empenhado/pago + áreas (factual,
fora do score)"; nota na Metodologia (fonte, casamento por nome, fora do score). `run_pipeline`
integra (graceful sem chave; `--emendas-year`, default 2025); schema + `scripts/extract_emendas.py` +
entrypoint `extract-emendas`; **3 testes novos** (parse BR, normalização, agregação) — 82 no total,
ruff limpo, tsc strict. **Execução real (2025): 6.310 emendas → 4.832 individuais casadas em 478/513
deputados** (não-casados = senadores/bancadas ou variação de nome).

## FEAT-33 — Pré-agregar `expenses.json` (53 MB)

**Descrição:** o `expenses.json` (53 MB, lançamento a lançamento) é relido inteiro no
`build_database`/`build_*`. Pré-agregar (por deputado/fornecedor) reduz memória e acelera o pipeline
e o run diário do worker.

**Notas técnicas:** gerar um artefato intermediário agregado (ex.: `expenses_by_deputy.json`,
`supplier_concentration.json`) no estágio de extração; `build_database` consome o agregado.
Determinístico (via `io.write_json`), com schema. Manter o `expenses.json` bruto para auditoria.

**Critérios de aceite:** `build_database` deixa de reler os 53 MB; tempo/memória menores; resultados
idênticos (mesmos scores/rankings); testes.

**Implementado (2026-06-22):** novo `expenses_aggregate.py` — `aggregate_expenses(expenses)` soma por
`(deputado, fornecedor)` num artefato pequeno (`data/expenses_aggregate.json`), preservando as chaves
exatas dos dois consumidores (concentração pela chave crua; sanção por `only_digits(tax_id)`) e o
`total_net` somado na ordem do arquivo. `concentration_from_aggregate` e
`sanction_evidence_from_aggregate` reproduzem **identicamente** `build_supplier_concentration`/
`build_sanction_evidence`. `build_database` passou a derivar concentração/evidências do **agregado**
(param `expenses_aggregate_payload`; `main` lê `expenses_aggregate.json` se existir e **não carrega**
o `expenses.json`). `run_pipeline`: estágio de agregação + **carga preguiçosa** do bruto (os 53 MB só
são lidos se algum intermediário precisar ser gerado) + `supplier_tax_ids` derivado do agregado.
Schema `expenses_aggregate.schema.json`, `scripts/aggregate_expenses.py`, entrypoint
`aggregate-expenses`. **Validado com dados reais:** `expenses.json` **51 MB → 4,6 MB** (~11×);
`build_database` a partir do bruto vs. do agregado = **byte-idêntico** (mesmos scores/rankings);
`run_pipeline --use-existing` (caso do worker) caiu para **~0,3 s e não lê mais os 51 MB**. **4 testes
novos** (equivalência agregado==bruto + `build_database` idêntico) — 77 no total, ruff limpo. O bruto
é mantido para auditoria.

## FEAT-34 — Governança de segredos via CI secrets

**Descrição:** quando o deploy (FEAT-27) for retomado, mover segredos (ex.:
`PORTAL_TRANSPARENCIA_API_KEY`) de `.env`/`credential.txt` locais para **CI secrets** do provedor,
com rotação e escopo mínimo.

**Notas técnicas:** depende da escolha de CI/CD do deploy (FEAT-27). Documentar o fluxo; nunca
commitar segredos (já há `.gitignore`/`.dockerignore`).

**Critérios de aceite:** segredos fora do repo, injetados pelo CI no build/deploy; processo
documentado; rotação possível.

---

## FEAT-35 — Lista das leis aprovadas por deputado ("quais leis, não só quantas")

**Descrição (pedido):** quantidade de proposições não é qualidade — nem toda lei nova beneficia a
população. Precisamos da **lista das leis propostas e aprovadas**, com o texto, para o cidadão
julgar o mérito (não só ver um número "viraram lei: N").

**Implementado (2026-06-28):** o ETL `legislative.py` passou a reter, por deputado, a **lista das
proposições de autoria que viraram norma** (`laws`): `id`, tipo, número, ano, **ementa**, **tema
oficial** e **link para a íntegra na Câmara** (`fichadetramitacao`). O `prop_index` capturou
`ementa`/`numero`/`ano`; na agregação, cada proposição com desfecho `became_law` entra na lista
(ordenada por ano/id desc). A lista flui para o `database.json` via o registro `legislative`
(impacto pequeno: **8,8 → 9,1 MB**; 464 leis no total; `legislative.json` ~1,0 MB). Card do deputado:
`<details>` "Ver as N proposições que viraram norma" com ementa + tema + link por lei, e o aviso
**"quantidade não é qualidade — leia a ementa e julgue; o portal não rotula a lei como boa/ruim"**.
Metodologia reforça a decisão ética (mostrar o **texto**, não classificar mérito automaticamente).
Schema atualizado (`laws`); teste estendido (lista/tema/link). Execução real: top = Laura Carneiro
com **18 leis** (a 1ª, um PRC que altera o Regimento Interno — exemplo de "lei" que não beneficia a
população, exatamente o ponto).

**Atualização (2026-06-28) — TODAS as proposições de autoria:** a pedido, passamos a incluir a lista
**completa** das proposições de autoria (não só aprovadas/arquivadas, mas também as **em
tramitação** etc.). Volume real: **32.413 proposições** (mediana 35, máx 761/deputado; 28 mil em
tramitação) — inviável inlinar no `database.json`. Solução: o `legislative.py` escreve **um arquivo
por deputado** em `data/propositions/<id>.json` (`write_proposition_files`) com a lista completa
(`id`, tipo, ano, **ementa**, tema, **outcome**, link); o card **carrega sob demanda** (`fetch`
cacheado em `lib/propositions.ts`) e agrupa **por desfecho** (Viraram norma / Em tramitação /
Arquivadas / Rejeitadas…). O `database.json` guarda só as **contagens** por desfecho — as listas
`laws`/`archived` inline foram **removidas** (database voltou de 9,8 → **8,8 MB**). `legislative.json`
caiu para ~0,75 MB; `data/propositions/` ~17 MB (635 arquivos, servidos por volume; git-ignored).
Schema novo `propositions.schema.json`; `run_pipeline` gera os arquivos no estágio legislativo
(graceful); `--propositions-dir`. **82 testes** (proposições com outcome), ruff limpo, tsc strict.

---

## FEAT-36 — Perfil completo por cargo (Senado, Dep. Estadual, Governador, Presidente)

**Descrição (pedido):** o portal deve prover, para **Senadores, Deputados Estaduais, Governadores e
Presidente**, **os mesmos detalhes** que hoje temos para os **Deputados Federais em exercício** —
score de integridade com os pilares, gastos (cota/verbas), votações, produção legislativa,
remuneração/custo público, cards, rankings, comparador etc. É preciso **pensar na melhor forma de
executar** mantendo **todas as features atuais da UI** e acrescentando os detalhes de cada cargo.

**Diferença para a FEAT-04:** a **FEAT-04 Fase 2** (✅) entregou a camada **eleitoral rasa** — lista de
**candidatos** por cargo/UF com **elegibilidade APTO/INAPTO** (fato, fora do score). A **FEAT-36** é o
passo **profundo**: o **perfil completo do titular em exercício** de cada cargo, com score e todos os
cards — o "raio-x" que hoje só o Dep. Federal tem. As duas se complementam (candidato × mandato).

**O desafio central:** o modelo de dados e o score nasceram **acoplados ao Deputado Federal** (API da
Câmara). Generalizar exige (1) abstrair a entidade, (2) tornar o **score modular por cargo** (alguns
pilares não existem no Executivo) e (3) **não inflar** um único `database.json`. Mantendo a UI atual.

**Notas técnicas — arquitetura proposta (a decidir no spike):**
- **Entidade genérica "ocupante de cargo"** (office-holder) com `office` (federal_deputy | senator |
  state_deputy | governor | president) e `sphere` (legislativo/executivo, federal/estadual).
  Generalizar `build_database` para emitir **um `database.json` por cargo** (ou um índice +
  `data/database/<office>.json`), preservando o **mesmo shape de campos** que o frontend já consome
  (score/fiscal/voting/legislative/compensation…), com os blocos **inaplicáveis ausentes/nulos**.
- **Score modular por cargo (pilares configuráveis):** Legislativo (Câmara/Senado/ALs) mantém
  custo + produção + faltas + incoerência + jurídico; **Executivo (Governador/Presidente) não tem
  votações/produção legislativa** → outro conjunto de pilares (ex.: execução orçamentária, atos,
  transparência, jurídico) ou perfil **factual sem score** numa 1ª versão. Pesos/tetos por cargo num
  arquivo de config, documentados na Metodologia.
- **UI mantendo as features atuais:** reaproveitar velocímetro, `PillarBars`, cards, gráficos,
  Rankings, Comparar, Mapa, História — parametrizados por cargo. Adicionar um **seletor de cargo (+UF)**
  global (o esqueleto já existe da FEAT-04: aba/seletor por cargo, deep-link). Pilares ausentes no cargo
  somem do card/gauge sem quebrar o layout. Carregamento por cargo **sob demanda** (como propositions/
  electoral) para não baixar tudo de uma vez.

**Notas técnicas — fontes por cargo (o ponto crítico, do mais fácil ao mais difícil):**
- **Senadores (Fase 1 — baixo risco):** **Senado Dados Abertos** (`legis.senado.leg.br/dadosabertos/`)
  — senadores, **CEAPS** (cota), **votações nominais**, matérias/autorias, comissões. Cliente análogo
  ao `camara.py` (mesmos pilares); é o que **mais reaproveita** o que já existe. ~81 senadores.
- **Presidente (Fase 2 — entidade única):** sem casa legislativa; perfil mais **factual** (remuneração,
  patrimônio/contas via TSE, atos) — poucos pilares; baixo volume, alto valor simbólico.
- **Governadores (Fase 3 — fragmentado):** Executivo estadual; gasto/atos nos **27 portais de
  transparência estaduais**, sem padrão/API comum (muitos exigem scraping). Incremental, estado a
  estado, com *skip* gracioso.
- **Deputados Estaduais (Fase 4 — o maior desafio):** **27 Assembleias Legislativas**, cada uma com
  portal/sistema próprio, **sem API unificada** e cobertura desigual. ~1.059 deputados. Começar pelas
  ALs com dados abertos decentes (ex.: SP/MG), incremental, cobertura/limitações na Metodologia.

**⚠️ Escopo/risco:** vai de **1 API federal** para **fontes federais (Câmara/Senado) + 27+ estaduais
heterogêneas**. **Fasear obrigatoriamente** e medir viabilidade por fonte antes de prometer cobertura
(como no spike da FEAT-29). Cada cargo entra quando a fonte permitir, com rótulo de cobertura honesto.

**Fases sugeridas:** 1) **Senado** (API unificada, reusa quase tudo) → 2) **Presidente** (factual) →
3) **Governadores** (portais estaduais, incremental) → 4) **Dep. Estaduais** (ALs, incremental por UF).

**Fase 1 — Senado com paridade ✅ (2026-06-30):** novo cliente `senado.py` (`SenadoClient`, espelha
`camara.py`, JSON via header `Accept`) + CEAPS via **CSV anual** (`despesa_ceaps_<ano>.csv`, casado ao
senador por nome normalizado) + builders de **votações** (faltas) e **autorias** (produção).
`run_pipeline_senado.py` reaproveita os builders genéricos (`fiscal_baseline`, `expenses_aggregate`,
`compensation` parametrizado com subsídio/verba do Senado, `legal_analysis` com `position_code=5`,
`build_database`) → **`data/database_senado.json`** (mesmo shape do federal). Frontend: **seletor de
cargo 🏛️ Câmara / ⚖️ Senado** no header (`loadDatabase(office)`, deep-link `office=senado`), reusando
**todos** os componentes (veloc./pilares/grid/rankings/comparar/mapa/história) sem mudança — a base do
Senado mantém a chave `deputies`; seção nova na Metodologia. **Execução real:** 81 senadores, CEAPS
2026 (8.396 lançamentos), 29.796 votos analisados, 31.974 autorias, 24 casados no TSE (Senado é
renovado em 2 turnos → cobertura parcial esperada), score **min 529 · mediana 757 · máx 942**. 6 testes
novos (94 no total), ruff limpo, `tsc` strict + `vite build` ok. **Ressalvas (documentadas):** (1)
**incoerência** fica neutra (a API de votações do senador não expõe orientação de bloco); (2) jurídico
cobre só os eleitos no pleito TSE de referência; (3) sanções reusam a lista CEIS da Câmara (pega
senadores que pagaram os mesmos CNPJs) — varredura dedicada do Senado é follow-up. **Sem mexer** no
pipeline federal (`run_pipeline.py`).

**Coerência por cargo + Destaques (2026-06-30):** a UI ficou **cargo-aware** via
`OfficeContext`/`useOffice()` — aba/KPIs/filtros/rankings/comparar/mapa/história/cards seguem o cargo
("Senador(es)"/"CEAPS"). Os **períodos apurados** passaram a ser informados por cargo (chips do Header
+ Metodologia): gastos do ano (parcial); **votações da legislatura** (Senado) vs. 2026 (Câmara);
**produção = autorias acumuladas no mandato** (Senado) vs. desfecho 2023–2026 (Câmara); cobertura TSE
**24/81** e **sanções amostrais** rotuladas honestamente. **Destaques (landing)** ficaram cargo-aware:
`insights.py` ganhou `--singular/--plural/--house` e omite cards inaplicáveis (sem desfecho/recesso);
`run_pipeline_senado` gera **`data/insights_senado.json`** (21 cards "senador"/"Senado —"); o frontend
carrega `OFFICES[office].insights`. Pendências: incoerência do Senado (orientação de bloco) e varredura
de sanções dedicada do Senado.

**Presidente — perfil factual, sem score ✅ (2026-06-30):** pesquisa prévia (fontes reais, não
suposição) mostrou que o Presidente **não cabe no molde do Senado**: sem CEAP/CEAPS, sem votações
nominais, e é **um único titular (n=1)** — sem pares para normalizar por percentil, um "score" não
teria base estatística honesta. O cartão corporativo do Executivo (CPGF) é **gasto institucional de
um órgão inteiro** (múltiplos servidores/portadores) — atribuí-lo ao Presidente pessoalmente seria
enganoso, então **não foi usado**. **Decisão do usuário:** perfil **factual, sem score/gauge**, com
produção via **Medidas Provisórias** (confirmado ao vivo: `tipoAutor == "Órgão do Poder Executivo"`
nos mesmos arquivos em massa já usados por `legislative.py` — filtro limpo, sem heurística).
- **Backend:** novo módulo `president.py` — `build_executive_output` reusa `classify_outcome`/
  `PROPOSITION_PAGE_URL`/`fetch_year`/`CURRENT_LEGISLATURE_YEARS` de `legislative.py`, filtrando por
  `siglaTipo=MPV` + autor Executivo (dedupe por id); `load_tse_profile` lê o candidato **eleito** do
  shard `data/electoral/<ano>/presidente/BR.json` (camada eleitoral, FEAT-04 Fase 2) — sem ETL novo
  para elegibilidade. Subsídio mensal reusa o **mesmo valor/fonte** de `compensation.MONTHLY_GROSS_SALARY`
  (R$ 46.366,19) — confirmado por pesquisa: **Decreto Legislativo nº 172/2022** iguala o subsídio de
  Presidente/Vice/Deputados/Ministros ao teto do STF (não é coincidência, é o mesmo número por lei).
  `scripts/extract_president.py` (standalone, não uma pipeline multi-estágio), entrypoint
  `extract-president`, estágio novo em `run_pipeline.py` (graceful, após o estágio eleitoral),
  schema `president.schema.json`. 11 testes novos (111 no total), ruff limpo.
- **Foto (2026-06-30 — a pedido):** pesquisada e validada a fonte oficial —
  `divulgacandcontas.tse.jus.br` (API DivulgaCandContas, **diferente** do CDN de arquivos em massa
  `cdn.tse.jus.br` geobloqueado fora do Brasil; este endpoint respondeu normalmente aqui).
  `fetch_candidate_detail` chama `GET /candidatura/buscar/{ano}/BR/{eleicao}/candidato/{sq_candidato}`
  (id da "Eleição Geral Federal 2022" = `2040602022`, descoberto via `GET /eleicao/ordinarias`) e lê o
  campo `fotoUrl`; `download_president_photo` baixa e salva em `data/photos/president.jpg` (idempotente
  — só baixa se o arquivo não existir), reusando a mesma pasta/volume `/photos` já servido pelo nginx
  para os deputados. `President.tsx` usa `<Avatar src="photos/president.jpg" .../>` (mesmo componente,
  fallback automático para placeholder se a foto faltar).
- **Frontend:** o Presidente **não** entra no seletor de cargo/`OFFICES` (esse mecanismo pressupõe
  `deputies[]` para grid/rankings/comparador — nada disso existe para n=1). Nova aba dedicada
  **"🇧🇷 Presidente"**, componente próprio `President.tsx`: foto oficial + badge de elegibilidade
  (reusa `.badge-apto`/`.badge-inapto` da camada eleitoral), card de subsídio com a nota da fonte, card
  de MPs por desfecho e a lista completa agrupada (**reusa** `groupByOutcome`/`OUTCOME_LABELS` de
  `lib/propositions.ts` — mesmo shape de `Proposition`). Nova seção na Metodologia explicando a
  ausência de score e a decisão de não usar o CPGF. `copy-data.mjs` copia `data/president.json`.
- **Execução real:** perfil = Luiz Inácio Lula da Silva (PT), APTO, eleito 2022, **foto oficial
  baixada** (161×225, 24,6 KB); **220 MPs emitidas** no mandato 2023–2026, **27 viraram lei**, 153 em
  tramitação. `tsc` strict + `vite build` ok; dados e foto servidos e verificados em 200 no container.
- **Decluttering (2026-07-02 — a pedido):** a aba ainda mostrava, por cima, a `SummaryBar` (KPIs de
  deputados/senadores) e os controles do `Header` específicos de cargo (seletor Câmara/Senado, lead,
  chips de período/sanções/votações/TSE) — poluía a visão de um perfil de titular único. `Header`
  ganhou a prop `simplified` (esconde seletor/lead/chips quando a aba é "president", mostra só marca +
  tema + `<h1>` dedicado "Score dos Políticos · 🇧🇷 Presidente da República"); `App.tsx` só renderiza
  `SummaryBar` fora dessa aba. De quebra, o nome do TSE (`LUIZ INÁCIO LULA DA SILVA`, caixa alta)
  ganhou `lib/format.titleCaseName` para exibir em título ("Luiz Inácio Lula da Silva"), consistente
  com o padrão de nomes já formatados de deputados/senadores. Verificado com Playwright headless
  (screenshot da aba Presidente sem KPIs/seletor + screenshot do Painel sem regressão); `tsc` strict +
  `vite build` ok.
- **Reposicionamento (2026-07-02 — a pedido):** o usuário pediu que "Presidente" ficasse **junto do
  seletor de cargo** (Câmara/Senado) no topo, não misturado nas abas de conteúdo (Painel/Deputados/
  Rankings/…). `Header.tsx` ganhou um 3º botão "🇧🇷 Presidente" dentro do próprio `.office-switch`
  (props novas: `presidentActive`/`onSelectPresident`), removido da lista `TABS` do `App.tsx`. Clicar
  em Câmara/Senado enquanto em "Presidente" navega de volta para o Painel (`onOfficeChange` também
  troca a aba). Reverificado com Playwright headless: os três botões (Câmara/Senado/Presidente)
  aparecem como opções irmãs no topo; navegação de volta testada; sem erros de console; `tsc` strict +
  `vite build` ok.

**Critérios de aceite:** modelo de dados e **score modular por cargo**; Senado com paridade de detalhe
ao Dep. Federal (score, pilares, gastos, votações, produção, remuneração, cards); seletor de cargo
(+UF) reaproveitando **todas** as features atuais da UI (gauge, pilares, rankings, comparar, mapa,
história), sem regressão para o Dep. Federal; Governadores/Presidente com o subconjunto de pilares
aplicável (ou perfil factual) claramente rotulado — **Presidente ✅**; Dep. Estaduais entrando
**incrementalmente** por estado; cobertura/limitações por cargo documentadas na Metodologia;
carregamento por cargo sob demanda (sem inflar um único `database.json`).

---

## FEAT-37 — Votação nominal individual e gastos no recesso (Câmara + Senado)

**Descrição (pedido):** o portal deve mostrar a **votação nominal de cada parlamentar** — descrição da
matéria, o voto, a data e o resultado — e os **gastos durante o recesso**. Objetivo geral: trazer
informações **úteis para o eleitor** entender quem são os políticos e o que fazem com o dinheiro
público (não só o score agregado).

**Achado ao investigar:** o **recesso já era calculado** para a Câmara (`recess_analysis.py` produzia
`recess_expenses`/`recess_signal`/`recess_activity_count` por deputado desde a Sprint 2), mas **nunca
tinha sido exposto no card** — só nos Rankings agregados. Para o Senado, o recesso **não existia** (o
pipeline passava `recess_payload=None`). O **voto individual** (não só a agregação de faltas/divergência
já usada no score) não existia para nenhum dos dois cargos.

### Backend

- **`voting_analysis.py`** (Câmara): `build_individual_vote_records(deputies, voting_details)` monta,
  por deputado, o histórico de **todas as votações nominais do período** — para cada uma, `date`
  (`dataHoraRegistro`), `description` (`descricao` da votação), `result` (`Aprovada`/`Rejeitada`,
  derivado de `aprovacao`) e `vote` (o voto do deputado, ou **"Ausente"** quando não registrou voto —
  o objetivo não é só mostrar o que ele votou, mas **se** votou). `write_deputy_vote_files` grava **um
  arquivo por deputado** (`data/votes/<id>.json`), no padrão das proposições (servido por volume,
  carregado sob demanda). `build_payload` ganhou o parâmetro opcional `votes_output_dir`; `run_pipeline`
  passa `data/votes`. Reprocessado com o **cache de 904 votações já existente**
  (`data/cache/votacoes/`, só refaz a chamada leve de metadados `/votacoes`) — **931 votações, 513
  arquivos, ~12 MB**.
- **`senado.py`**: a API do Senado já traz, por voto (`/senador/{id}/votacoes`), `DescricaoVotacao`,
  `DescricaoResultado`, `SessaoPlenaria.DataSessao` e até a **`Materia.Ementa`** (texto da matéria) —
  mais rico que a Câmara, sem chamada extra. `describe_senate_vote` traduz códigos de ausência do
  Senado (`MIS`=missão oficial, `LIC`=licença, `P-NRV`=não registrou voto) em rótulos legíveis.
  `build_individual_vote_records` gera o mesmo shape (`date/description/matter/ementa/result/vote`),
  gravado em `data/votes_senado/<id>.json` (reusa `write_deputy_vote_files`). **Execução real: 81
  senadores, ~16 MB.**
- **Recesso do Senado (novo):** o CEAPS já tinha a coluna `DATA` (DD/MM/AAAA), **descartada até
  agora** — `build_ceaps_expenses` passou a converter e incluir `document_date`. Como a API do Senado
  não expõe um equivalente a eventos/discursos por data (a correlação de atividade da Câmara depende
  disso), `recess_analysis.build_spending_only_payload` (novo, reusa `build_recess_periods`/
  `sum_recess_expenses`/`build_summary` — só pula a chamada de atividade) mede **apenas o gasto** no
  recesso. Sinal `spending_activity_unavailable` deixa claro que não há dado de atividade para este
  cargo (não confundir com "gastou sem atividade" da Câmara, que **checou** e não achou nada).
  **Execução real: R$ 1.654.309,99 gastos no recesso pelos 81 senadores.**
- Schema `votes.schema.json`; `.gitignore` (`data/votes/`, `data/votes_senado/`); 12 testes novos (100
  no total), ruff limpo.

### Frontend

- **`lib/votes.ts`** (novo): `loadVotes(deputyId, office)` — fetch + cache em memória, escolhe
  `data/votes/` ou `data/votes_senado/` via `OfficeMeta.votesDir` (campo novo). `voteClass` colore o
  badge do voto (Sim=verde, Não=vermelho, Ausente=cinza, Abstenção/outro=azul).
  `RECESS_SIGNAL_LABELS` traduz o sinal do recesso para o rótulo exibido.
- **`DeputyDetail.tsx`**: novo componente `VoteHistory` (mesmo padrão de `AuthoredPropositions` —
  botão "🗳️ Ver o histórico de votação nominal" carrega sob demanda), dentro da seção "Votações
  nominais"; lista rolável com data, badge do voto, resultado, matéria/ementa (quando houver) e a
  descrição. Nova seção **"Gastos no recesso"** — gasto no período, parcela do gasto total e (só na
  Câmara, via `office.recessHasActivityData`) atividade registrada; rótulo honesto do sinal.
- **Tipos**: `VoteRecord` e `RecessAnalysis` em `types.ts`; `OfficeMeta` ganhou `votesDir` e
  `recessHasActivityData`.
- **Metodologia**: nova explicação da votação individual e do recesso, com a diferença de cobertura
  entre Câmara (gasto × atividade) e Senado (só gasto — fonte não tem atividade por data).
- `copy-data.mjs` copia `data/votes/` e `data/votes_senado/` recursivamente para dev.

**Critérios de aceite:** card do parlamentar mostra o histórico individual de votação (data, descrição,
voto, resultado) e os gastos no recesso, para Câmara e Senado; ausências aparecem explicitamente;
diferença de cobertura do recesso entre cargos documentada; `tsc` strict + `vite build` ok; dados reais
gerados e servidos (não só a estrutura).

---

## FEAT-38 — Perfil municipal: Prefeitos e Vereadores

**Descrição (pedido, 2026-07-02):** estender a cobertura por cargo (FEAT-04/FEAT-36) ao nível
**municipal** — Prefeitos e Vereadores. Registrado no roadmap a pedido do usuário durante a preparação
para publicação; **nenhuma implementação foi iniciada** — este item é só o registro do escopo futuro,
com os riscos já mapeados para quem for fasear depois.

**Por que é o item mais difícil do roadmap (pior que Governadores/Dep. Estaduais):**
- **Escala**: o Brasil tem **5.570 municípios**. Mesmo faseando por UF (como planejado para Dep.
  Estaduais/Governadores em FEAT-04), o número de fontes é ~2 ordens de grandeza maior que o problema
  já difícil dos 27 portais estaduais.
- **Fragmentação de fontes**: cada prefeitura/câmara municipal tem seu próprio portal de
  transparência (quando tem) — sem padrão de API comum, muitas sem dados abertos estruturados,
  cobertura extremamente desigual (capitais e grandes cidades tendem a ter portal decente; a maioria
  dos municípios pequenos não tem nada consultável programaticamente).
- **Câmaras Municipais** (para Vereadores) são ainda mais heterogêneas que as Assembleias Legislativas
  estaduais — muitas sem qualquer publicação de despesas/votações em formato aberto.

**Fontes candidatas (a validar por spike antes de qualquer implementação):**
- **TSE `consulta_cand`** — já cobre Prefeito e Vereador (mesmo arquivo usado pela camada eleitoral,
  FEAT-04 Fase 2; `CD_CARGO` tem códigos próprios para esses cargos) → a camada **eleitoral**
  (candidatos + elegibilidade APTO/INAPTO) sai **praticamente de graça** do mesmo pipeline já existente
  em `electoral.py`, sem nenhum ETL novo — provavelmente o único incremento **barato** deste item.
  Executivo/legislativo municipal em exercício (score completo, à la FEAT-36) exigiria fonte por
  município, o que é o problema caro.
- **Portais de transparência municipais individuais** — sem padrão; provável necessidade de scraping
  caso a caso (contraria o ethos do projeto de fontes oficiais estruturadas/sem scraping frágil).
- **CGU/Portal da Transparência** — cobre transferências federais para municípios (FPM, convênios),
  não despesas/votações do legislativo municipal em si.

**Recomendação (mesma lógica das fases anteriores):** **não** tentar cobertura nacional. Se retomado:
1. **Camada eleitoral municipal** (TSE, candidatos Prefeito/Vereador com elegibilidade) — reusa
   `electoral.py` quase sem mudança, é o único passo de baixo risco.
2. **Spike de viabilidade por capital/grande cidade** — validar 3–5 portais municipais com dados
   abertos decentes (ex.: São Paulo, Belo Horizonte) antes de prometer qualquer cobertura de "perfil
   completo" (score) para Prefeitos/Vereadores.
3. Fasear cidade a cidade, com *skip* gracioso e cobertura documentada — nunca afirmar cobertura
   nacional que a fonte não sustenta.

**Critérios de aceite (quando retomado):** no mínimo, elegibilidade eleitoral (TSE) de Prefeitos e
Vereadores na camada eleitoral existente; perfil completo (score) tratado como **incremental por
cidade**, nunca como promessa nacional; cobertura e limitações claramente documentadas na Metodologia,
como em todos os demais cargos.
