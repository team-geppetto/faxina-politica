# Status do Projeto

Atualizado em: 2026-06-30

## Sumário Executivo

A **Faxina Política** (ex-"Score dos Políticos", ex-"Polígrafo Político") tem ETL funcional, **score de Integridade multidimensional** (fiscal,
jurídico, ineficiência e incoerência) e um **frontend novo em React/Vite servido por nginx em
Docker**. As Sprints 1–3 estão substancialmente entregues; o **CI/CD local** (worker com cron
diário) já roda, e da Sprint 4 seguem pendentes a **camada de IA** e o **deploy público** (adiado).
Foram integrados com **dados reais** votações nominais 2026, TSE consulta_cand 2022, produção
legislativa, **frentes** e **emendas** parlamentares; a **varredura completa de sanções** (14.318
fornecedores) foi **concluída** (15 sanções → 15 deputados penalizados). Pilares informativos novos (interesse próprio,
frentes, emendas) ficam **fora do score**; abas **Rankings** e **Comparar** e exportação de card
foram entregues. O `expenses.json` (53 MB) foi **pré-agregado** (run do worker em ~0,3 s).

## Implementado

- Base JAMstack com geração de arquivos estáticos em `data/`, incluindo `data/database.json`.
- Ambiente Docker: serviço `app` (Python/ETL) e serviço `frontend` (build Vite → nginx), com `data/`
  montado como volume read-only; serviço opcional `frontend-dev` (Vite hot-reload).
- Extração da Câmara: deputados, detalhes individuais, despesas CEAP, eventos, discursos,
  órgãos/comissões, proposições e **votações nominais** (`/votacoes`, `/votos`, `/orientacoes`).
- Baseline fiscal por deputado, UF e partido em `data/fiscal_baseline.json`.
- **Score de Integridade multidimensional**: `1000 − (fiscal[−300] + jurídico[−400] +
  ineficiência[−150] + incoerência[−150])`, com penalidades capadas por pilar e rankings derivados.
- Pilar **fiscal**: penalidade por desvio de gastos vs. média (geral/UF/partido) + agravante por
  fornecedor sancionado.
- Pilar **ineficiência**: ausência em votações nominais de plenário, com **tolerância** (ausências
  até 15% não penalizam; acima disso, escala até o teto).
- Pilar **incoerência**: divergência do voto vs. orientação do partido, **expandida para
  blocos/federações** (ex.: "PT/PCdoB/PV" vincula cada membro), casando tokens contra siglas reais.
  **Reaplicada aos dados em 2026-06-21** (ver "Execuções com dados reais").
- Pilar **jurídico** (`tse.py` + `legal_analysis.py`): ingestão do **CSV oficial `consulta_cand`**
  do TSE (arquivo/dir/glob local) **ou download automático** (`--download`/`run_pipeline --tse-year`
  baixam e extraem `consulta_cand_<ano>.zip`), casamento por nome civil normalizado + UF com
  **desempate por data de nascimento**; *skip* gracioso sem fonte. O CDN do TSE bloqueia alguns
  ambientes (403) — fallback de arquivo local mantido.
- Cliente do Portal da Transparência (CEIS/CNEP/CEPIM) com **retry/backoff** e extração resiliente
  por fornecedor (uma falha não aborta a varredura).
- Remuneração/verbas (`compensation.json`), produtividade (`performance.json`) e análise de recesso
  (`recess_analysis.json`).
- **Frontend** em React + TypeScript + Vite (gráficos Recharts), servido por nginx em Docker:
  busca/filtros (partido, UF, faixa de score, ordenação), velocímetro com quebra pelos quatro
  pilares, fotos dos deputados, distribuição de score, análise por partido e dispersão clusterizada
  por partido/candidato. **Tema claro/escuro/automático** (padrão claro, persistente, sem flash;
  gráficos seguem o tema). **Filtro de orientação** (esquerda/centro/direita, classificação
  editorial em `lib/spectrum.ts`), **gráfico de bolhas** (integridade × gasto × custo público, cor
  por orientação, faixas de score sombreadas) e **integridade média por orientação**.
- **Mapa de bolhas clusterizado** (Task 17), centerpiece do Painel: clusters por
  **partido/estado/orientação** (alternáveis); cada bolha é um deputado com foto, **área ∝ custo
  público anual estimado** (escala global comparável); **pódio 🥇🥈🥉** dos três maiores gastões
  **reativo aos filtros** (medalhas também nas bolhas); **spotlight** no hover (foto destacada,
  fundo em cinza) e **animação de flutuação**; **callout** com Gasto CEAP no ano, taxa de ausência e
  custo público anual; clique abre o card completo. Circle-packing próprio em `lib/pack.ts` (port do
  d3, **sem dependência nova**); o scatter anterior virou painel "Dispersão". Duas visões
  alternáveis: **🎠 Carrossel** (um cluster por vez, setas/teclado/atalhos) e **🗺️ Mapa do Brasil**
  (FEAT-14, **silhueta geográfica real** via GeoJSON das UFs em `data/geo/br-states.geojson`,
  projeção própria sem `d3-geo`: choropleth por UF ∝ gasto total + cluster de bolhas no centroide de
  cada estado). Ambas as visões têm **⤢ Maximizar** em tela cheia (FEAT-15, Esc fecha). O mapa
  (FEAT-16) tem **zoom/pan** (botões ＋/−/⤾, roda do mouse e arrastar), **auto-zoom** ao filtrar um
  estado, e toggle de cor **💰 Gasto ↔ 🧭 Orientação** (heatmap por orientação dominante da UF). No
  mapa há ainda um toggle **👥 Clusters ativos/ocultos** (FEAT-18): com clusters ocultos, cada UF
  mostra um **cartão HTML agregado** (glassmorphism, posicionado por `getScreenCTM`, legível em
  qualquer zoom) — em "Gasto", gasto total + nº de deputados; em "Orientação", uma linha por
  orientação (nº + gasto, **ordenada pelo maior gasto**). Ao **⤢ Maximizar**, a **barra de filtros**
  fica fixa no topo da tela cheia.
- **Rodapé** (FEAT-17): marca do movimento — logo **`data/logos/TEAM-GEPPETTO.png`** + crédito
  **"Created by Team-Geppetto · 2026"**. O Creative Commons foi **removido** (2026-06-19); a stamp
  do Pinóquio (PNG transparente) chegou a ser testada no topo direito e no card da landing, mas foi
  **removida a pedido**.
- **Landing de insights (FEAT-03):** pop-up com **carrossel de destaques** ao abrir, lido de
  `data/insights.json` (**editável/versionado**, gerado por `insights.py`): números factuais da base
  (custo médio × **salário mínimo**, maior gastão, proposições que viraram lei, score médio) +
  reflexão editorial. Salário mínimo **versionado/editável**; "não mostrar novamente" persiste; Esc
  fecha; botão 💡 Destaques reabre; respeita o tema. Wired no `run_pipeline`. **Redesenho + 11 cards**
  focados em **salários e benefícios** (subsídio, verba de gabinete, auxílio-moradia, CEAP, ajuda de
  custo, recesso…), com chip de categoria e métrica-herói; rótulos factuais e honestos, mensagem
  cívica forte só no card de reflexão (editorial). **+12 cards de reflexão** (baseados em
  `insights.txt`: saúde, moradia, foro, "pele em risco", "representantes ou chefes?", motivação ao
  voto…), apartidários e sem citar pessoas → **23 cards** no total. Card com **fundo branco/sólido**;
  carrossel **embaralha e mostra 10 aleatórios** por abertura, com **auto-avanço** (barra de
  progresso, pausa no hover) + setas/dots/teclado.
- **Polimento de UI/UX (P1 — FEAT-09/08/06):** layout mais enxuto (descrições de painel colapsáveis
  via `InfoNote`/`<details>`, header reduzido, barra de filtros sticky); estética moderna
  (**glassmorphism** nos painéis/KPIs com tokens `--glass*`, tipografia `Space Grotesk` em
  títulos/números, **gradiente de score** vermelho→âmbar→verde no velocímetro); carrossel com
  **auto-play** pausável (▶/⏸), **transição de slide** e **entrada das bolhas em cascata** — tudo
  respeitando `prefers-reduced-motion`.
- **Microinterações (P2 — FEAT-07):** counters animados nos KPIs e no velocímetro (`useCountUp`),
  **skeleton** de carregamento (no lugar do spinner), hover dos cards mais rico e sistema de
  **toasts**; no carrossel, painel à direita do cluster com **nº de deputados** e **gasto total** em
  fonte grande.
- **Busca & deep-link (P2 — FEAT-12):** autocomplete na busca (abre o deputado); **filtros, aba e
  deputado refletidos na URL** (hash `#/deputado/:id` + query), link compartilhável e restaurado no
  reload; botão **🔗 Copiar link** com toast.
- **Transparência (FEAT-19):** nova aba **Metodologia** (apartidária, só dados públicos do governo)
  com **período apurado** explícito (CEAP de 2026 **acumulado/parcial**; custo anual = **projeção**;
  votações 2026; TSE 2022; sanções amostrais), **fontes oficiais com links** (Câmara/CGU/TSE),
  fórmula do score, cobertura e **limitações & ética**; chip do header e rótulos do app deixam claro
  "parcial"/"estimado".
- **Correções de UI (2026-06-21):**
  - **FIX-03 — card atrás do cluster maximizado:** ao **⤢ Maximizar** o painel e clicar na foto de
    um deputado, o card abria **atrás** da tela cheia. O overlay do `DeputyDetail` tinha `z-index: 50`
    contra `z-index: 1000` do `.cluster-root.expanded`; elevado para **1500** (acima do cluster,
    abaixo dos toasts em 2000). `tsc` strict ok, imagem reconstruída e servida.
  - **FIX-04 — valores do carrossel "estouravam" a formatação:** no painel lateral do carrossel
    (`.cluster-stats`), os valores de **nº de deputados** e **custo público** quebravam/transbordavam
    em painéis estreitos. Novo componente **`FitText`** mantém o valor em **uma linha** e o **escala
    automaticamente** (via `transform: scale()`, que não altera o box de layout → sem laço com o
    `ResizeObserver`) para caber na largura disponível; reage à largura do painel e ao número
    animado. `tsc` strict ok, imagem reconstruída e servida.
- **CI/CD local — worker (FEAT-26, 2026-06-21):** serviço `worker` no Compose roda o ETL num **cron
  diário (02:00 BRT)** atualizando `data/` (ambiente controlado; sem deploy público). Agendador em
  Python puro (`worker.py`, sem novas deps), com fuso `America/Sao_Paulo` (fallback UTC-3); modo
  `--once` para rodar sob demanda; **log por execução** (`data/cache/pipeline_<ts>.log`) e resumo em
  `data/last_run.json`. `io.write_json` agora é **atômico** (tmp + `os.replace`), então o frontend
  nunca lê um `database.json` pela metade. Segredos via `.env` (`.env.example` versionado). 64
  testes, ruff limpo; validado em container. **Em execução**: `docker compose up -d worker`
  (`restart: unless-stopped`), cron diário às **02:00 `Asia/Dubai`** (fuso alterado em 2026-06-22;
  configurável via `--tz`). O run diário usa **`--use-existing`** (reconsolida o `database.json` a
  partir dos intermediários, rápido; a varredura de sanções roda como processo dedicado à parte).

## Camada eleitoral por cargo (FEAT-04 Fase 2 ✅ — 2026-06-29)

Primeira fatia da separação por cargo (**Opção 2** do `ULTIMO_CHAT.txt`): nova aba **Eleição 2022**
com **todos os candidatos** de uma eleição de referência, por **cargo e UF**, a partir do
`consulta_cand` do TSE. Cobre os **6 cargos titulares** (Presidente, Governador, Senador, Dep.
Federal, Estadual e Distrital — exclui vice/suplente) e carrega o sinal **factual** de
**elegibilidade APTO/INAPTO** + resultado do pleito — **informativo, fora do score**.

- **Backend:** `electoral.py` (novo ETL) lê os 29 CSVs já em `data/tse/` e grava a camada **fatiada
  por cargo/UF** (`data/electoral/<ano>/<cargo>/<UF>.json` + `index.json`), no padrão das proposições
  (git-ignored, servida por volume, carregada sob demanda). `tse.py` ganhou `load_all_candidates`,
  `ELECTORAL_POSITIONS` e os campos de cargo. Schema `electoral.schema.json`, `extract-electoral`,
  estágio no `run_pipeline` (graceful, reusa a fonte TSE do pilar legal). 6 testes novos (88 no total),
  ruff limpo.
- **Frontend:** aba **Eleição 2022** com seletor **cargo + UF** (lê o índice), lista com nome de urna,
  partido, **badge APTO/INAPTO** e 🏆 eleito, busca, contadores (candidatos · inaptos · eleitos),
  **card do candidato** (modal) e **deep-link** (`epos`/`euf`/`ecand`); seção nova na Metodologia.
  `lib/electoral.ts` (fetch+cache), tipos, `copy-data.mjs`. `tsc` strict + `vite build` ok.
- **Execução real 2022:** **28.461 candidatos, 2.734 INAPTO**, 109 shards (~7 MB). Contagens batem com
  os números oficiais (10.630 cand. a Dep. Federal → 513 eleitos; 27 senadores eleitos). Caso **Deltan
  Dallagnol** (PR, Dep. Federal) validado: **INAPTO / ELEITO POR QP** — o sinal de inelegibilidade que
  "some" entre os deputados em exercício (todos APTO) aparece corretamente na camada por candidato.
- **Pendente (próximas fases):** Dep. Estaduais/Governadores **em exercício** (fontes estaduais
  fragmentadas); reaplicar com `consulta_cand_2026` (ago/2026).

## Senado com paridade ao Dep. Federal (FEAT-04 Fase 1 + FEAT-36 Fase 1 ✅ — 2026-06-30)

Primeiro cargo a receber o **perfil completo** (score multidimensional + todos os cards), além do Dep.
Federal. **Seletor de cargo 🏛️ Câmara / ⚖️ Senado** no header troca a base exibida; **todos** os
componentes da UI (velocímetro, pilares, grid, rankings, comparar, mapa, história) são reusados sem
mudança.

- **Backend:** `senado.py` (`SenadoClient` espelhando `camara.py`, JSON via header `Accept`) +
  **CEAPS** via CSV anual (`despesa_ceaps_<ano>.csv`, casado ao senador por nome normalizado) +
  builders de **votações** (faltas) e **autorias** (produção). `run_pipeline_senado.py` reaproveita os
  builders genéricos (`fiscal_baseline`, `expenses_aggregate`, `compensation` parametrizado com
  subsídio/verba do Senado, `legal_analysis` `position_code=5`, `build_database`) →
  **`data/database_senado.json`** (mesmo shape do federal; percentis dentro do cargo). 6 testes novos
  (94 no total), ruff limpo. **Sem mexer** no pipeline federal.
- **Frontend:** `loadDatabase(office)` (Câmara↔Senado), seletor no header, deep-link `office=senado`,
  rótulos cargo-aware, `copy-data.mjs` + seção nova na Metodologia. `tsc` strict + `vite build` ok.
- **Execução real:** **81 senadores**, CEAPS 2026 (8.396 lançamentos), 29.796 votos analisados, 31.974
  autorias, 24 casados no TSE (Senado renovado em 2 turnos → cobertura parcial esperada); score
  **min 529 · mediana 757 · máx 942**. Maior CEAPS: Beto Faro (PT-PA), R$ 289 mil.
- **Ressalvas (documentadas na Metodologia):** (1) **incoerência** fica neutra (a API de votações do
  senador não expõe orientação de bloco); (2) jurídico cobre só os eleitos no pleito TSE de referência;
  (3) sanções reusam a lista CEIS da Câmara (pega senadores que pagaram os mesmos CNPJs) — varredura
  dedicada do Senado é follow-up.
- **UI cargo-aware (2026-06-30):** todos os rótulos seguem o cargo via um `OfficeContext`/`useOffice()`
  (aba/KPIs/filtros/rankings/comparar/mapa/história/cards → "Senador(es)"/"CEAPS"). Os **períodos
  apurados** são informados por cargo no Header (chips) e na Metodologia: gastos do ano (parcial),
  **votações da legislatura** (Senado) vs. 2026 (Câmara), **produção = autorias acumuladas** (Senado)
  vs. desfecho 2023–2026 (Câmara), cobertura TSE **24/81** e **sanções amostrais** rotuladas.
- **Destaques (landing) do Senado:** `insights.py` ficou cargo-aware (`--singular/--plural/--house`);
  `run_pipeline_senado` gera **`data/insights_senado.json`** (21 cards, "senador"/"Senado —"; os cards
  de "viraram lei" e "recesso", inaplicáveis, são omitidos). O frontend carrega o arquivo do cargo
  selecionado (`OFFICES[office].insights`).

## Presidente — perfil factual, sem score (FEAT-36 Fase 1b ✅ — 2026-06-30)

Próxima fase da FEAT-36. Pesquisa prévia (não suposição) mostrou que o Presidente **não cabe no molde
do Senado**: sem CEAP/CEAPS, sem votações nominais, e é **um único titular (n=1)** — sem pares para
normalizar por percentil, um score não teria base estatística honesta. O cartão corporativo do
Executivo (CPGF) é **gasto institucional de um órgão inteiro** (múltiplos servidores) — atribuí-lo ao
Presidente pessoalmente seria enganoso, então **não foi usado**. Decisão: perfil **factual, sem
score/gauge**, com produção via **Medidas Provisórias** (única espécie legislativa exclusiva do
Executivo).

- **Backend:** novo módulo `president.py` reusa `classify_outcome`/`PROPOSITION_PAGE_URL`/`fetch_year`/
  `CURRENT_LEGISLATURE_YEARS` de `legislative.py`, filtrando `siglaTipo=MPV` + autor
  `"Órgão do Poder Executivo"` (confirmado ao vivo — filtro limpo, sem heurística). Elegibilidade lida
  do candidato **eleito** já gerado pela camada eleitoral (`data/electoral/2022/presidente/BR.json`,
  FEAT-04 Fase 2) — sem ETL novo. Subsídio mensal reusa o **mesmo valor/fonte** de
  `compensation.MONTHLY_GROSS_SALARY` (R$ 46.366,19) — o **Decreto Legislativo nº 172/2022** iguala o
  subsídio de Presidente/Vice/Deputados/Ministros ao teto do STF (mesmo número por lei, não
  coincidência). `scripts/extract_president.py` standalone, entrypoint `extract-president`, estágio
  novo em `run_pipeline.py` (graceful). 11 testes novos (111 no total), ruff limpo.
- **Foto (a pedido, 2026-06-30):** fonte oficial validada — API **DivulgaCandContas** do TSE
  (`divulgacandcontas.tse.jus.br`), **diferente** do CDN de arquivos em massa (`cdn.tse.jus.br`,
  geobloqueado fora do Brasil) — este endpoint respondeu normalmente neste ambiente.
  `fetch_candidate_detail` busca o candidato (id da eleição 2022 = `2040602022`) e lê `fotoUrl`;
  `download_president_photo` baixa para `data/photos/president.jpg` (idempotente, mesma pasta/volume
  `/photos` já servida pelo nginx para os deputados). Executado: **foto real baixada (161×225,
  24,6 KB)**, servida em 200.
- **Frontend:** o Presidente **não** entra no seletor de cargo (esse mecanismo pressupõe `deputies[]`
  para grid/rankings/comparador — não existe para n=1). Nova aba dedicada **"🇧🇷 Presidente"**
  (`President.tsx`): **foto oficial** + badge de elegibilidade (reusa as classes da camada eleitoral),
  card de subsídio com a fonte, e as MPs por desfecho com lista completa agrupada (**reusa**
  `groupByOutcome`/`OUTCOME_LABELS` de `lib/propositions.ts`). Nova seção na Metodologia.
- **Execução real:** perfil = Luiz Inácio Lula da Silva (PT), APTO, eleito 2022, com foto; **220 MPs
  emitidas** no mandato 2023–2026, **27 viraram lei**, 153 em tramitação. `tsc` strict + `vite build`
  ok; dados e foto servidos e verificados em 200 no container.
- **Decluttering (2026-07-02 — a pedido):** a aba ainda mostrava por cima a `SummaryBar` (KPIs de
  deputados/senadores) e os controles do `Header` de cargo (seletor Câmara/Senado, lead, chips) — sem
  sentido para um perfil de titular único. `Header` ganhou a prop `simplified` (esconde tudo isso,
  mostra só marca + tema + `<h1>` dedicado) quando a aba é "president"; `SummaryBar` só renderiza fora
  dela. Nome do TSE (caixa alta) passou por `lib/format.titleCaseName` para exibir formatado. Verificado
  com Playwright headless (screenshots antes/depois, sem erros de console, sem regressão no Painel).
- **Reposicionamento (2026-07-02 — a pedido):** "Presidente" passou a ficar **junto do seletor de
  cargo** Câmara/Senado no topo (3º botão dentro do `.office-switch`), em vez de nas abas de conteúdo
  abaixo. Clicar em Câmara/Senado a partir do Presidente volta para o Painel automaticamente.
  Reverificado com Playwright headless: os três aparecem como opções irmãs, navegação de volta ok, sem
  erros de console, `tsc` strict + `vite build` ok.

## Votação nominal individual e gastos no recesso (FEAT-37 ✅ — 2026-06-30)

Pedido do usuário: mostrar a **votação nominal de cada parlamentar** (descrição, voto, data, resultado)
e os **gastos no recesso**, com foco em informação útil ao eleitor — não só o score agregado.

- **Achado:** o **recesso já era calculado para a Câmara** desde a Sprint 2
  (`recess_analysis.recess_expenses`/`recess_signal`/`recess_activity_count`), mas **nunca aparecia no
  card** — só nos Rankings agregados. Para o Senado o recesso **não existia** (`recess_payload=None`).
  O **voto individual** (para além da agregação de faltas/divergência que já alimenta o score) não
  existia para nenhum dos dois cargos.
- **Câmara:** `voting_analysis.build_individual_vote_records` monta o histórico por deputado
  (data/descrição/resultado/voto, com **"Ausente"** explícito quando não há registro), gravado em
  `data/votes/<id>.json` (padrão das proposições, sob demanda). Reprocessado reaproveitando o **cache
  de 904 votações já existente** — só a chamada leve de metadados foi refeita. **513 arquivos, ~12 MB,
  931 votações no período.**
- **Senado:** a API já traz `DescricaoVotacao`/`DescricaoResultado`/`DataSessao` e até a **ementa da
  matéria** por voto (mais rico que a Câmara, sem chamada extra); `describe_senate_vote` traduz códigos
  de ausência do Senado (missão oficial, licença, não registrou voto). **81 arquivos, ~16 MB.**
- **Recesso do Senado (novo):** o CEAPS tinha a coluna `DATA`, **descartada até agora** — passou a virar
  `document_date`. Como o Senado não expõe atividade (eventos/discursos) por data,
  `recess_analysis.build_spending_only_payload` mede **só o gasto** (sinal
  `spending_activity_unavailable`, distinto do "gastou sem atividade" da Câmara, que checou e não
  achou). **Execução real: R$ 1.654.309,99 gastos no recesso pelos 81 senadores.**
- **Frontend:** `lib/votes.ts` (fetch+cache por cargo via `OfficeMeta.votesDir`); `DeputyDetail` ganhou
  o componente `VoteHistory` (sob demanda, como as proposições) dentro de "Votações nominais", e uma
  seção nova **"Gastos no recesso"** (com correlação de atividade só na Câmara,
  `office.recessHasActivityData`). Metodologia documenta a diferença de cobertura entre cargos.
- 12 testes novos (100 no total), ruff limpo, `tsc` strict + `vite build` ok; dados reais gerados,
  servidos e verificados em 200 no container.

## Redesenho do score (planejado — FEAT-20/21/22)

**Problema identificado:** deputados/partidos com gasto alto ainda exibem score alto ("todos
parecem bons"). Causas: (1) modelo só de **punição a partir de 1000** (sem mérito → teto colado);
(2) pilar fiscal **relativo** (só pune acima da média → gasto absoluto fica invisível); (3) pilares
zerados/curtos (jurídico = 0) empilham todos perto de 1000 (~935); (4) **sem produção legislativa**
(não medimos desfecho das proposições nem eficiência de custo).

**Conceito proposto:** sair de "punir desvios" para **"custo × entrega para a sociedade"** — um
deputado caro só pontua alto se entregar valor. Eixos: custo absoluto ao contribuinte; produção
legislativa (proposições aprovadas/leis × arquivadas); eficiência (custo ÷ entrega); presença &
coerência; risco; e tema/impacto. Mudanças: fiscal **absoluto**, adicionar **mérito**, **normalizar
por percentil**, pesos transparentes na Metodologia. "Benéfico ao povo" tratado com **ética**: fatos
e tema primeiro (API da Câmara), sinais objetivos de interesse público × próprio, e qualquer camada
de impacto **editorial/versionada/separada dos fatos** (IA com disclosure). Detalhamento e fases em
[`BACKLOG.md`](BACKLOG.md):

- **FEAT-20 (Fase 1) ✅:** recalibrado com dados atuais — pilares **normalizados por percentil**
  (Custo ao contribuinte 250, Baixa produção 200, Faltas 120, Incoerência 80, Jurídico 150, Sanção
  100). Distribuição passou de ~935 empilhado para **min 537 · mediana 753 · máx 990**; caro+
  improdutivo agora cai. Documentado na Metodologia; 50 testes, ruff limpo; `database.json` 0.3.0.
- **FEAT-21 (Fase 2) ✅:** novo ETL `legislative.py` (arquivos em massa da Câmara, legislatura
  2023–2026) → por deputado: proposições de autoria, **arquivadas, rejeitadas e as que viraram lei**,
  temas e `output_index`. O **pilar de produção** passou a usar esse desfecho (percentil), com
  fallback ao índice de atividade. Execução real: **506/513 com produção, 409 viraram lei**. Seção
  "Produção legislativa" no card; `run_pipeline` integra (graceful). Schema + testes com fixtures.
- **FEAT-22 (Fase 3) ✅:** **temas oficiais** da Câmara por proposição (fato, exibidos no card) +
  **agrupamento editorial** em áreas de interesse público (`lib/themeAreas.ts`, versionado, com
  disclaimer). **Decisão ética:** não rotulamos automaticamente "benéfico/maléfico" (evita viés) — a
  camada de tema/impacto é informativa e **fica fora do score**; eventual IA futura seria editorial e
  só de texto. Documentado na aba Metodologia.
- **FEAT-35 (lista das proposições de autoria) ✅ (2026-06-28):** "quais, não só quantas" — o card
  carrega **sob demanda** a lista **completa** das proposições de autoria do deputado, **agrupada por
  desfecho** (viraram norma / em tramitação / arquivadas / rejeitadas…), com tipo, ano, **ementa**,
  tema oficial e **link** para a íntegra na Câmara, e o aviso **"quantidade não é qualidade — leia e
  julgue"** (sem rótulo automático de mérito). Como são **32.413 proposições** (máx 761/deputado), a
  lista vai em **um arquivo por deputado** (`data/propositions/<id>.json`, ~17 MB no total, servido
  por volume) — o `database.json` guarda só as **contagens** (voltou a 8,8 MB). `legislative.py` gera
  os arquivos; schema `propositions.schema.json`.
- **Ajuste de layout (Metodologia):** cards reordenados para os dois painéis de 1 coluna ("Como o
  score" e "Cobertura atual") emparelharem na mesma linha; os demais permanecem em largura total.

**Novos itens de backlog (surgiram do redesenho do score)** — ver `BACKLOG.md`:

- **FEAT-23 ✅ (2026-06-21):** sinal factual de "interesse próprio" — rubrica **versionada**
  (`self_interest.py`) que conta proposições de autoria sobre **remuneração/privilégio do
  Legislativo** (co-ocorrência privilégio+parlamentar p/ evitar falso positivo). **Fora do score**,
  exibido no card + Metodologia (mede o **tema** — ampliar **ou** reduzir privilégios). Real: **44
  deputados com ≥1, 65 proposições**. Robustez: `fetch_year` com **gzip+retry** (download de 100+ MB
  deixou de truncar → ~48s).
- **FEAT-24 ✅ (2026-06-21):** produção **"sem dado" tratada como neutra** — deputados sem registro
  no `legislative.json` ficam fora da distribuição de percentil (`productivity_percentile = None` →
  penalidade 0), em vez de cair no fundo da régua. Os **7 suplentes recém-empossados** saíram de
  prod_pen 199 → **0** (+199 de integridade cada). Teste novo; 55 testes, ruff limpo; `database.json`
  remontado (servido ao vivo).
- **FEAT-25 ✅ (2026-06-21):** nova **aba Rankings** a partir dos `rankings` já gerados no
  `database.json` (sem novo ETL) — 7 boards (top 10): maiores gastos CEAP, gastos no recesso, menor
  integridade, maiores penalidades, maiores ausências, maior divergência do partido + "viraram lei"
  (derivado de `legislative.became_law`). Linhas com foto, partido·UF e métrica; **clique abre o
  card** (reusa o deep-link FEAT-12); rótulos honestos de período.

## Consistência de período (resolvido)

- **FIX-02 — projeção do CEAP para 12 meses (✅):** `compensation.py` agora deriva os **meses
  completos** do ano-base (descarta o último se parcial — jan–jun → 5 meses), calcula a **média
  mensal** sobre eles (ex.: R$ 54.532, antes R$ 22.721 com o ÷12 incorreto) e **projeta o CEAP**
  para o ano (`ceap.annual_projected`); o `estimated_public_cost` usa o CEAP projetado
  (`basis: "annual_projection"`), enquanto `year_to_date_reimbursed` segue sendo o acumulado
  parcial. `compensation.json`/`database.json` reprocessados; 49 testes passam, ruff limpo. O score
  fiscal não muda (usa razões no mesmo período).
- **Renomeação para "Score dos Políticos"** (Task 18): marca, `<h1>` e título/meta do `index.html`
  (antes "Polígrafo Político" / "O SERASA dos políticos").
- **Robustez de rede**: retry em `TimeoutError` e erros transitórios nos clientes Câmara e Portal
  (antes, um timeout derrubava o run inteiro); varredura de votações em janelas de 28 dias (a
  `/votacoes` rejeita intervalos largos) com cache incremental por votação (`--cache-dir`).
- Suíte de testes (82, ruff limpo) cobrindo ETL, score multidimensional, votações (janelas, cache,
  blocos), TSE (CSV, desempate por nascimento), sanções (retry incl. **broken pipe/OSError** +
  **retomada incremental**), recesso, produção "sem dado", **sinal de interesse próprio**,
  **pré-agregação de despesas** (equivalência ao bruto), **frentes** e **emendas** parlamentares,
  escrita atômica de JSON e o agendador do worker.

## Execuções com dados reais (esta fase)

- **Votações nominais 2026**: 919 votações de plenário varridas → ~86 nominais. Pilares de
  ineficiência/incoerência alimentaram o `database.json`.
- **Incoerência por bloco reaplicada (2026-06-21)**: reexecutado o `build_voting_analysis` (mesmo
  período 2026-01-01→06-17, isolado, com `--cache-dir data/cache/votacoes` — 904 votações em cache
  para reexecuções futuras quase instantâneas) e remontado o `database.json`. A expansão por
  bloco/federação fez os votos com orientação **vinculante** saltarem de **6.740 → 13.461** (~2×) e
  os deputados com orientação vinculante de **158 → 253**; as divergências de **522 → 615** e os
  deputados com ≥1 divergência de **117 → 159**. No `database.json`, a penalidade de incoerência
  passou a atingir **159 deputados** (antes 117) — os maiores ganhos foram de membros da federação
  "PT/PCdoB/PV" (PCdoB/PV/PT), antes invisíveis sob o rótulo da federação. 54 testes, ruff limpo,
  schema válido.
- **TSE consulta_cand 2022** (27 CSVs por estado, 10.630 candidatos a deputado federal):
  **499/513 deputados casados (97,3%), 0 ambíguos, 0 penalizados**.
  - *Achado metodológico:* todos os casados estão **APTO** — deputados em exercício foram eleitos,
    logo tinham candidatura apta. O `consulta_cand` **não revela risco jurídico atual** de quem já
    está no mandato; o pilar jurídico "de verdade" exige outra fonte (processos/inelegibilidade do
    TSE, condenações em órgão colegiado/CNJ).
- **Sanções (Portal) — varredura completa concluída (2026-06-27)**: os **14.318 fornecedores** foram
  consultados (retomada incremental — checkpoint append-only em `data/cache/sanctions/progress.jsonl`,
  reexecuções pulam o já feito, falhas transitórias reconsultadas, robusto a broken pipe/OSError).
  Resultado: `sanctions.json` `status: ok`, **15 sanções CEIS**; após remontar o `database.json`,
  **15 deputados** ficam com o agravante de fornecedor sancionado (−100 cada), ante 3 na amostra
  inicial de 1.500 (a passada completa revelou +12 — sobretudo postos de combustível e uma companhia
  de saneamento). Rodou no container dedicado `sanctions` (resumível, sobrevive a logout/reinício do
  Docker), **parado** ao concluir. Engine coberta por testes (resume, orçamento de tempo,
  partial/ok).
- **Fotos dos deputados (Bug 01) — resolvido**: o host da Câmara bloqueia hotlink cross-origin (o
  `<img>` direto do navegador falha). Solução: `scripts/download_photos.py` baixa as fotos para
  `data/photos/<id>.jpg`, servidas pelo nginx em `/photos` (volume ao vivo); o `Avatar` tenta
  local → remoto (`referrerPolicy=no-referrer`) → placeholder. **Executado: 513/513 fotos baixadas
  (15 MB), 0 falhas**, servidas em 200 pelo nginx. Basta recarregar o frontend (hard refresh).
- **`database.json` remontado** com todas as fontes reais: **15 deputados** com agravante de
  fornecedor sancionado (−100 cada, após a varredura completa de 2026-06-27), 0 penalidades jurídicas
  (todos APTO), 267 com ineficiência (após a tolerância de 15%, ante 501 sem ela), 159 com incoerência
  (após a reaplicação por bloco de 2026-06-21). Após a recalibração por percentil (FEAT-20), a
  distribuição do score é **min 537 · mediana 753 · máx 990** (não mais empilhada perto de 935).

## Estado atual dos artefatos de dados

- `legal_analysis.json` — ✅ dados reais de 2022 (499 casados, 0 penalidades).
- `voting_analysis.json` — ✅ 2026; **incoerência por bloco já reaplicada (2026-06-21)** — 253
  deputados com orientação vinculante, 159 com ≥1 divergência. Cache em `data/cache/votacoes/`.
- `sanctions.json` — ✅ varredura **completa** (`status: ok`, 14.318 consultados, 15 sanções CEIS →
  15 deputados penalizados). Checkpoint em `data/cache/sanctions/progress.jsonl`.
- `legislative.json` — ✅ legislatura 2023–2026 (produção + temas + sinal de interesse próprio).
- `expenses_aggregate.json` — ✅ pré-agregado (4,6 MB) consumido pelo `build_database` (FEAT-33).
- `frentes.json` — ✅ frentes por deputado (1230 no catálogo; FEAT-31).
- `emendas.json` — ✅ emendas individuais 2025 (4.832 casadas em 478/513; FEAT-32).
- `data/electoral/2022/` — ✅ camada eleitoral por cargo/UF (FEAT-04 Fase 2): `index.json` + 109
  shards (28.461 candidatos, 2.734 INAPTO, ~7 MB; git-ignored, servida por volume).
- `database_senado.json` — ✅ perfil completo dos 81 senadores (FEAT-04 Fase 1 / FEAT-36), mesmo shape
  do `database.json`; intermediários em `data/senado/` (git-ignored). Servido em paralelo ao federal.
- `insights_senado.json` — ✅ Destaques (landing) do Senado, cargo-aware (21 cards); servido em
  paralelo ao `insights.json`.
- `president.json` — ✅ perfil factual do Presidente (FEAT-36 Fase 1b): elegibilidade, subsídio e
  220 MPs (27 viraram lei); sem score. Aba própria, fora do seletor de cargo.
- `data/photos/president.jpg` — ✅ foto oficial (API DivulgaCandContas/TSE), servida por volume em
  `/photos`, mesmo mecanismo dos deputados.
- `database.json` — ✅ **consolidado** com todas as fontes acima. Servido pelo frontend
  (`localhost:8080`) via volume ao vivo.

## Parcialmente Implementado

- Pilar jurídico: pronto e validado com dados reais, mas as penalidades ficam ~0 para deputados em
  exercício (limitação da fonte `consulta_cand`, ver acima). Precisa de fonte complementar.
- Incoerência: melhoria por bloco/federação **reaplicada ao `voting_analysis.json` e ao
  `database.json` (2026-06-21)**. Pendência remanescente: orientações puramente posicionais
  (Governo/Oposição) ainda não são atribuídas por falta de mapa de filiação a bloco.
- Sanções: ✅ **completas** — pipeline resiliente com retomada incremental; a varredura dos 14.318
  fornecedores **foi concluída** (15 sanções → 15 deputados penalizados) e já está no `database.json`.
- Frontend: entregue e funcional; falta deploy público (FEAT-27, adiado), refino de
  acessibilidade/Core Web Vitals e o painel "Discurso × Prática" (depende da IA).
- Pipeline/automação: `run_pipeline.py` orquestra tudo e o **worker (FEAT-26) já roda o cron diário**
  (02:00 `Asia/Dubai`) em ambiente controlado; falta apenas a **publicação pública** (deploy, FEAT-27).
- **Despesas pré-agregadas (FEAT-33)**: `expenses_aggregate.json` (4,6 MB vs. 53 MB) alimenta o
  `build_database` com resultados **idênticos**; o run diário do worker (`--use-existing`) caiu para
  **~0,3 s** sem reler o `expenses.json`.
- **Frentes parlamentares (FEAT-31)**: ETL `frentes.py` por deputado (1230 frentes no catálogo);
  `database.json` guarda `frentes_count` (mediana 208) e o card exibe a contagem (factual, fora do
  score); lista completa em `frentes.json`.
- **Emendas parlamentares (FEAT-32)**: ETL `emendas.py` (Portal da Transparência); emendas
  individuais de 2025 agregadas por deputado (4.832 casadas em 478/513) — contagem, valores e áreas
  no card (factual, fora do score); detalhe em `emendas.json`.

## Ainda Não Implementado

- **FEAT-29** — Fonte jurídica de risco atual (inelegibilidades/processos TSE, condenações CNJ,
  contas de campanha rejeitadas). **Spike de dados reais (2026-06-28):** o 403 do CDN do TSE era
  **geobloqueio** (de IP **brasileiro** baixa **200**), mas a inspeção dos arquivos mostrou que a via
  de **contas rejeitadas é um beco sem saída em bulk**: a prestação de contas são **390 MB de
  transações sem coluna de "aprovada/rejeitada"** — o **julgamento** só existe na API
  **DivulgaCandContas** (per-candidato, frágil). E o único sinal do `consulta_cand`, a situação
  **APTO/INAPTO**, **não se aplica aos deputados em exercício** (1.024 APTO × 2 INAPTO em 2022, e os
  INAPTO — ex.: Deltan Dallagnol — foram cassados/removidos → os 513 atuais são todos APTO). A fonte
  autoritativa **CNJ CNCIAI segue bloqueada por reCAPTCHA**. **Conclusão:** a Opção 1 (jurídico para o
  mandato atual) é **vazia**; o sinal de **elegibilidade migra para a camada eleitoral (FEAT-04 Fase
  2)**, onde vale por candidato. Decisão de produto em aberto (ver `ULTIMO_CHAT.txt`); detalhes na
  FEAT-29 do `BACKLOG.md`.
- **FEAT-36** — **Perfil completo por cargo** (Senado, Dep. Estadual, Governador, Presidente):
  **Senado** (✅ 2026-06-30) e **Presidente** (✅ 2026-06-30, perfil factual — ver seção acima)
  entregues. **Faltam Governadores** (27 portais estaduais) e **Dep. Estaduais** (27 ALs sem API
  unificada, o maior desafio) — fasear pela viabilidade da fonte. Detalhes e arquitetura na FEAT-36 do
  `BACKLOG.md`.
- **FEAT-34** — Governança completa de segredos via CI secrets (relevante quando o deploy for
  retomado).
- **Deploy público (FEAT-27)**: frontend em Cloudflare Pages — **adiado** por decisão de produto até
  o portal estar maduro, com todas as features necessárias e testadas. (O **CI/CD local — FEAT-26**
  já foi entregue; ver "Implementado".)
- Item de produto/UX **em andamento**: **FEAT-04** (separar por cargo — **expandido (2026-06-28)**
  para incluir **Governadores e Deputados Estaduais**, dado o contexto eleitoral 2026; estratégico/
  grande, com **27 fontes estaduais fragmentadas** — fasear: Senado → camada eleitoral TSE →
  ALs/Governadores incrementais). A **Fase 2 (camada eleitoral TSE) foi entregue (✅ 2026-06-29** — ver
  seção acima), levando junto o sinal de **elegibilidade APTO/INAPTO por candidato** que absorve o
  pilar jurídico (FEAT-29); **faltam** o Senado (Fase 1) e os cargos estaduais em exercício (Fases
  3–4). Já entregues: pacote da Task 20 (FEAT-06/07/08/09/12/14), Rankings
  (FEAT-25), sinal de interesse próprio (FEAT-23), comparador (FEAT-10), exportar card (FEAT-11) e
  **scrollytelling / aba História (FEAT-13)**.

## Status Por Sprint

- **Sprint 1 — Fundação de Dados:** praticamente concluída.
- **Sprint 2 — Motor Lógico:** score multidimensional implementado e testado; fiscal, votações e
  jurídico executados com dados reais. Falta a fonte jurídica complementar e a IA da incoerência.
- **Sprint 3 — Portal Cidadão:** portal React/Vite com filtros, velocímetro, perfis, fotos,
  gráficos por partido, mapa do Brasil e **aba Rankings** entregue e rodando em Docker; falta
  deploy em CDN e o painel "Discurso × Prática".
- **Sprint 4 — IA, Polimento e Lançamento:** majoritariamente pendente.

## Próximos Passos

> **Já entregues** (ver [`BACKLOG.md`](BACKLOG.md)): incoerência por bloco, **sanções completas
> (FEAT-28 ✅, 2026-06-27)**, CI/CD local (FEAT-26), interesse próprio (FEAT-23), produção "sem dado"
> (FEAT-24), Rankings (FEAT-25), comparador (FEAT-10), exportar card (FEAT-11), pré-agregação
> (FEAT-33), frentes (FEAT-31), emendas (FEAT-32) e scrollytelling/aba História (FEAT-13).

1. ~~**Sanções completas**: varredura dos 14.318 fornecedores.~~ ✅ **Concluída em 2026-06-27**
   (15 sanções → 15 deputados; container `sanctions` parado; `database.json` remontado).
2. **FEAT-30 — Camada de IA** (sumarização temática + "Discurso × Prática"): núcleo da Sprint 4;
   **exige decisão de orçamento** (sai do alvo R$ 0,00).
3. **Separar por cargo (estratégico/grande, fontes fragmentadas) — fasear:**
   - **FEAT-04** — camada eleitoral por cargo: **Fase 1 Senado ✅ 2026-06-30 + Fase 2 (TSE) ✅
     2026-06-29**; faltam Governadores/Dep. Estaduais em exercício.
   - **FEAT-36** — **perfil completo por cargo**: **Senado ✅ 2026-06-30** (paridade com o Dep.
     Federal) e **Presidente ✅ 2026-06-30** (perfil factual, sem score — aba própria). Próximos:
     **Governadores** (portais estaduais) → **Dep. Estaduais** (ALs).
4. ⏸️ **FEAT-29 (pilar jurídico real) — adiado**: spike de 2026-06-28 mostrou que a Opção 1 (mandato
   atual) é **vazia** — contas rejeitadas não vêm em bulk no TSE (só DivulgaCandContas per-candidato),
   deputados em exercício são todos APTO, e o CNJ tem reCAPTCHA. O sinal de elegibilidade migra para a
   **camada eleitoral (FEAT-04 Fase 2)**. Reabrir a Opção 1 só com decisão de fonte/custo.
5. ⏸️ **Deploy (FEAT-27) + segredos via CI (FEAT-34) — adiados**: publicação em Cloudflare Pages só
   **depois** de o portal estar maduro/testado. Por ora, ambiente controlado.

## Possíveis Melhorias

- **Score:** tornar pesos/tolerâncias configuráveis (arquivo de config); combinar fontes jurídicas;
  cruzar incoerência com discurso (IA — FEAT-30). (Pré-agregação do `expenses.json` e retomada
  incremental das sanções **já feitas** — FEAT-33/FEAT-28.)
- **Dados/robustez:** mapa de filiação a bloco para orientações posicionais (Governo/Oposição);
  cruzamento voto×frente (frentes não publicam orientação — exigiria camada editorial).
- **Frontend/operação:** exibir a **cobertura de cada pilar** (ex.: "jurídico: fonte cobre só
  registro de candidatura"); code-splitting do bundle; acessibilidade; página/rota por deputado.
- **Qualidade:** validação automática dos `data/*.json` contra os `schemas/*.schema.json` no CI.
