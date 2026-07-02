
---

# 📄 PRD: Polígrafo Político (MVP Eleições 2026)

## 1. Visão Executiva e Proposta de Valor

O **Polígrafo Político** é uma plataforma cívica, apartidária e de código aberto projetada para funcionar como o "SERASA dos Políticos". A missão é mitigar a assimetria de informação nas eleições de 2026, entregando ao eleitor um **Score de Integridade (0 a 1000)** gerado de forma 100% automatizada e lastreado em dados públicos cruzados.

* **Público-Alvo:** Eleitores brasileiros, jornalistas investigativos e entidades de transparência.
* **Foco do MVP:** Deputados Federais em exercício que são pré-candidatos às eleições de outubro de 2026.
* **Custo Operacional Meta:** R$ 0,00 (Hospedagem em CDN pública e processamento Serverless).

---

## 2. Arquitetura de Sistemas e Infraestrutura (JAMstack)

Para garantir resiliência contra picos de tráfego em época eleitoral sem incorrer em custos de servidores, a arquitetura elimina o banco de dados em tempo real.

* **Motor de Extração (Backend):** Scripts Python orquestrados via GitHub Actions (Cron Jobs).
* **Armazenamento (Database):** Arquivos estáticos estruturados (`database.json`) gerados pelo motor e hospedados no repositório.
* **Interface (Frontend):** Framework de sites estáticos (Next.js ou Astro).
* **Entrega e Hospedagem:** AWS CloudFront Pages ou Cloudflare Pages (CDN Global), servindo o conteúdo pré-renderizado instantaneamente.

---

## 3. Matriz de Dados e Governança de APIs

O cruzamento inteligente de dados é o núcleo do produto. Para evitar bloqueios técnicos (*Rate Limits*) e garantir estabilidade, as seguintes políticas de consumo são obrigatórias:

### 3.1. Portal da Transparência (Dados Restritos)

* **Objetivo:** Cruzamento do uso de verbas com fornecedores suspeitos (Malha Fina).
* **Governança de Limites:**
* Horário comercial: 400 requisições/minuto.
* Janela de folga (00:00 às 06:00 BRT): 700 requisições/minuto.


* **Diretriz Técnica:** O GitHub Actions executará o *job* principal diariamente às **05:00 UTC (02:00 BRT)**. O script deverá implementar um *Throttle* hardcoded de **5 requisições por segundo**.

### 3.2. Câmara dos Deputados (Dados Abertos)

* **Objetivo:** Captura de despesas (CEAP), assiduidade e votações nominais.
* **Governança de Limites:** Limite de 100 itens por chamada HTTP.
* **Diretriz Técnica:** Uso obrigatório de paginação (parâmetros `&itens=100&pagina=X`). Implementação do padrão *Exponential Backoff* obrigatória para interceptar o erro HTTP 429 (Too Many Requests).

### 3.3. Fontes de Qualificação (TSE e IA)

* **TSE (DivulgaCand):** Processamento estático em lote via CSV/API para validar status jurídico e candidatura ativa.
* **Google News e Redes Sociais:** Extração via RSS e APIs sociais, com sumarização temática processada por modelos de IA pública (LLMs leves) limitados estritamente à categorização de tópicos, nunca emitindo juízo de valor sobre o Score.

---

## 4. O Motor do Score (Regras de Negócio e Algoritmo)

O candidato inicia com um crédito de **1000 pontos**. O score final ($S$) é calculado deduzindo-se as penalidades acumuladas ($P$) nos quatro pilares de análise:

$$S = \max \left( 0, 1000 - (P_{fiscal} + P_{juridico} + P_{ineficiencia} + P_{incoerencia}) \right)$$

### Estrutura de Penalidades ($P$):

| Pilar de Avaliação | Gatilhos de Penalidade | Limite de Dedução |
| --- | --- | --- |
| **Risco Fiscal** | Gastos percentuais acima da média legislativa. **Agravante:** -100 pontos por nota fiscal emitida para CNPJ listado no CEIS/CEPIM. | Máximo -300 pts |
| **Risco Jurídico** | Processos ativos na base do TSE ou condenações ativas em órgãos colegiados (Ficha Limpa). | Máximo -400 pts |
| **Ineficiência** | Ausências não justificadas contabilizadas nas sessões deliberativas de Plenário. | Máximo -150 pts |
| **Incoerência** | Voto divergente do posicionamento oficial da Frente Parlamentar à qual pertence ou discurso majoritário (IA). | Máximo -150 pts |

---

## 5. Diretrizes de UX/UI e Design

O portal deve ser desenhado sob a ótica *Mobile-First*, garantindo carregamento ultrarrápido (Core Web Vitals). O design prioriza a credibilidade e a leitura instintiva de dados complexos.

### Regras Visuais:

* **Paleta Base Neutra:** Interface em escala de cinza/branco. Expressamente proibido o uso de cores partidárias na estrutura do site.
* **Cores Semânticas Restritas:** Uso exclusivo para indicadores de integridade.
* Verde: 800 - 1000 pontos (Bom)
* Amarelo: 500 - 799 pontos (Alerta)
* Vermelho: 0 - 499 pontos (Crítico)



### Wireframe Estrutural:

* **Home Page:** Layout limpo tipo buscador. Barra central com *auto-complete* para nome ou estado do parlamentar.
* **Hero (Perfil do Candidato):** Exibição central do "Velocímetro de Score".
* **Cards de Auditoria:** Acordeões sanfonados detalhando exatamente onde os pontos foram deduzidos, exibindo o lastro probatório (ex: link para a nota fiscal suspeita).
* **Termômetro de Coerência:** Layout em duas colunas cruzando "O que o candidato fala" (Discurso) vs. "Como o candidato vota" (Urna), destacando divergências.

---

## 6. Composição do Time (O Squad)

Para garantir a velocidade exigida pelo ciclo eleitoral de 2026, a equipe deve ser enxuta e multifuncional:

1. **Product Owner / PO (Você):** Curadoria das regras do Score, homologação do algoritmo matemático e gestão do backlog.
2. **Tech Lead / Scrum Master:** Gestão da arquitetura, CI/CD, chaves de API e resolução de gargalos técnicos.
3. **Engenheiro de Dados (Python):** Construção dos scripts ETL, tratamento dos *rate limits* governamentais e formatação do `database.json`.
4. **Especialista IA / Prompt Engineer:** Ajustes dos prompts de categorização de texto para garantir zero alucinação do modelo na análise de discursos.
5. **UX/UI Designer:** Criação de protótipos em alta fidelidade e biblioteca de componentes semânticos.
6. **Desenvolvedor Frontend:** Implementação do portal estático consumindo a estrutura JSON.

---

## 7. Backlog e Roadmap Ágil (Sprints de 2 Semanas)

### 🏃 Sprint 1: Fundação de Dados

* **Foco:** Conexão com as APIs oficiais, tratamento dos limites de requisição e geração do *baseline* de gastos.
* **Entregáveis:**
* Repositório configurado.
* Script de extração de despesas da Câmara (com paginação e backoff) rodando.
* Geração do primeiro `database.json` base.



### 🏃 Sprint 2: O Cérebro Matemático (Malha Fina)

* **Foco:** Cálculo real das deduções, cruzamento com o Portal da Transparência e a lógica do Score.
* **Entregáveis:**
* Algoritmo matemático implementado no Python.
* Cruzamento bem-sucedido de CNPJs de gabinetes contra o cadastro de inidôneos do Governo.



### 🏃 Sprint 3: O Portal Cidadão (Vitrine)

* **Foco:** Construção da interface em Next.js/Astro e plotagem dos dados visuais.
* **Entregáveis:**
* Ambiente de homologação online.
* Busca interativa e velocímetros de nota funcionando e lendo o JSON de forma estática.



### 🏃 Sprint 4: Inteligência, Polimento e Lançamento

* **Foco:** Camada de IA, auditoria final e implantação.
* **Entregáveis:**
* Módulo de IA cruzando discursos e frentes parlamentares implementado.
* Pipelines de CI/CD finalizados (Site se reconstrói ao detectar nova extração).
* **Lançamento oficial em Produção.**