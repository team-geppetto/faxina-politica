# Funcionalidades — Score dos Políticos

Resumo público do que o portal já entrega. Para o histórico técnico completo de cada entrega
(datas, números de execução real, decisões de arquitetura), ver [`STATUS.md`](STATUS.md); para
o backlog detalhado item a item, ver [`BACKLOG.md`](BACKLOG.md).

## Cargos cobertos

| Cargo | Perfil | O que tem |
| --- | --- | --- |
| **Deputados Federais** (513) | Completo, com score | Todos os pilares abaixo + card completo |
| **Senadores** (81) | Completo, com score | Mesmos pilares (exceto incoerência, ver limitações) |
| **Presidente da República** | Factual, sem score | Elegibilidade, subsídio, Medidas Provisórias |
| **Candidatos a todos os cargos** (eleição de referência 2022) | Camada eleitoral | Elegibilidade (APTO/INAPTO) por candidato, cargo e UF |

## Score de Integridade (0–1000)

Cada Deputado/Senador começa em 1000 pontos; penalidades **normalizadas por percentil entre
os pares do mesmo cargo** (não em valor absoluto) descontam por pilar, capadas individualmente:

- **Custo ao contribuinte** — gasto público absoluto (cota + subsídio + verbas) vs. os pares.
- **Produção legislativa** — proposições de autoria e desfecho (virou lei / arquivada /
  rejeitada), com tolerância para quem não tem registro (não penaliza suplentes recém-empossados).
- **Ineficiência** — ausência em votações nominais de plenário, com tolerância de 15%.
- **Incoerência** — divergência do voto individual vs. a orientação do partido/bloco/federação.
- **Jurídico** — situação de candidatura no TSE (limitação documentada: só cobre registro,
  não risco jurídico atual de quem já está no mandato).
- **Sanções** — fornecedor pago que consta como sancionado (CEIS/CNEP/CEPIM).

Pesos, tetos e a fórmula completa estão documentados na aba **Metodologia** do portal — nada
disso é escondido do usuário final.

## Informação factual (fora do score, mas no card)

- **Histórico de votação nominal individual** — cada votação nominal do parlamentar: data,
  descrição da matéria, o voto e o resultado (inclusive ausências explícitas).
- **Gastos no recesso constitucional** — quanto e (na Câmara) correlacionado com atividade
  registrada no período.
- **Lista completa das proposições de autoria** — agrupadas por desfecho, com ementa e link
  para a íntegra na Câmara ("quantidade não é qualidade — leia e julgue").
- **Frentes parlamentares** e **emendas parlamentares individuais** (Portal da Transparência).
- **Sinal de "interesse próprio"** — proposições de autoria sobre remuneração/privilégio do
  próprio Legislativo (tema, não intenção; conta tanto ampliação quanto redução de privilégios).
- **Temas oficiais** das proposições + agrupamento editorial em áreas de interesse público.

## Portal (frontend)

- **Painel** com mapa de bolhas clusterizado (partido/estado/orientação), mapa do Brasil real
  (GeoJSON), dispersão integridade × gasto, distribuição de score.
- **Rankings** (maiores gastões, viraram lei, maiores penalidades, maior divergência…),
  **Comparador** de até 3 parlamentares lado a lado, **exportar card** como imagem.
- **Busca com autocomplete**, filtros (partido/UF/faixa de score/orientação), tudo refletido
  na URL (deep-link compartilhável).
- **Aba História** (scrollytelling) e **landing de insights** editorial/factual em carrossel.
- Tema claro/escuro/automático, acessível, responsivo.

## Dados e pipeline

- **Zero dependências de runtime de terceiros** no backend (só `urllib` da stdlib) — ver
  [`CLAUDE.md`](CLAUDE.md).
- **Sem banco de dados**: tudo estático, gerado por um pipeline de ETL determinístico
  (`scripts/run_pipeline.py`) e servido como JSON.
- **CI/CD local**: um worker roda o pipeline num cron diário, escrevendo atomicamente em
  `data/` (o frontend nunca lê um arquivo pela metade).
- **Integridade dos artefatos**: manifesto de checksums SHA-256 (`write-checksums`) — ver
  [`SECURITY.md`](SECURITY.md).

## Roadmap futuro

- **Governadores e Deputados Estaduais** — 27 fontes estaduais fragmentadas; a camada
  eleitoral (TSE) já cobre a elegibilidade desses candidatos. Perfil completo (score) fica
  para fases incrementais por estado — ver FEAT-04/FEAT-36 no `BACKLOG.md`.
- **Prefeitos e Vereadores** — o próximo nível, ainda mais fragmentado (~5.570 municípios).
  Registrado como item exploratório de longo prazo — ver FEAT-38 no `BACKLOG.md`.
- **Camada de IA** — sumarização temática e painel "Discurso × Prática" (discurso × voto).
  Pendente de decisão de orçamento (sai do alvo de custo R$ 0,00 do projeto).
- **Deploy público** — hoje o portal roda em ambiente controlado (Docker local); a publicação
  num host público (ex.: Cloudflare Pages) é adiada até o portal estar maduro e testado.
