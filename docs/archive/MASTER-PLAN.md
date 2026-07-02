
---

# 📘 Documento Diretor do Projeto: Polígrafo Político

## 1. Visão Executiva e Proposta de Valor

O **Polígrafo Político** é uma plataforma cívica, apartidária e de código aberto projetada para funcionar como o "SERASA dos Políticos". O objetivo é combater a assimetria de informação nas eleições entregando ao eleitor um **Score de Integridade (0 a 1000)** gerado de forma 100% automatizada e baseada em dados públicos irrefutáveis.

* **Público-Alvo:** Eleitores, jornalistas investigativos e entidades de transparência.
* **Foco do MVP (Eleições Outubro/2026):** Deputados Federais em exercício que são pré-candidatos.
* **Custo Operacional Meta:** R$ 0,00 (Arquitetura Serverless e uso de cotas gratuitas).

---

## 2. Arquitetura de Sistemas e Infraestrutura (JAMstack)

Para garantir alta disponibilidade durante picos de acesso (véspera de eleição) sem custos de servidores, o sistema não possuirá um banco de dados tradicional rodando em tempo real.

* **Motor de Extração (Backend):** Scripts agendados rodando na nuvem (ex: GitHub Actions).
* **Armazenamento (Database):** Arquivos estáticos (JSON/Markdown) gerados e atualizados periodicamente pelo motor.
* **Interface (Frontend):** Framework de sites estáticos (Astro ou Next.js).
* **Hospedagem e Entrega (CDN):** CloudFront Pages (ou Cloudflare Pages), garantindo carregamento instantâneo em qualquer região do Brasil.

---

## 3. Matriz de Dados e Governança de APIs

O sistema dependerá de fontes governamentais. Para evitar bloqueios automáticos (*Rate Limits*) e garantir a estabilidade do portal, as seguintes regras de engenharia são obrigatórias:

### A. Portal da Transparência (API Restrita)

* **Uso:** Cruzamento de notas fiscais com empresas inidôneas/suspensas (Malha Fina).
* **Regra de Acesso:** Exige Token gerado via Gov.br.
* **Governança (Rate Limit):**
* Limite diurno: 400 requisições/minuto.
* Limite madrugada (00:00 às 06:00 BRT): 700 requisições/minuto.


* **Decisão Técnica:** O motor de extração rodará no Github Actions sempre às **05:00 UTC (02:00 BRT)**. O script terá um *Throttle* limitador de no máximo **5 requisições por segundo**.

### B. Câmara dos Deputados (Dados Abertos)

* **Uso:** Despesas de gabinete, assiduidade em plenário, frentes parlamentares e votações nominais.
* **Regra de Acesso:** Aberta (Métodos GET e HEAD).
* **Governança (Paginação):** A API restringe o retorno a 100 itens por chamada.
* **Decisão Técnica:** Os scripts devem obrigatoriamente implementar paginação dinâmica (lendo os metadados da resposta) e rotinas de *Exponential Backoff* (pausar e tentar novamente) caso recebam Erro HTTP 429 (Muitas Requisições).

### C. Camada Qualitativa (IA e Mídia)

* **Uso:** Captura de notícias (Google News RSS) e postagens de redes sociais.
* **Decisão Técnica:** Utilização de modelos de Inteligência Artificial de baixo custo para sumarizar os "3 temas mais defendidos" pelo político e contrastar com suas votações.

---

## 4. O Motor do Score (Regras de Negócio)

Todo político inicia com **1000 pontos**. O algoritmo fará deduções baseadas em quatro pilares de infrações ou ineficiências:

1. **Risco Fiscal (Máx. -300 pts):**
* Métrica: Gasto anual comparado à média da Câmara legislativa.
* Gatilho Grave: Dedução imediata de 100 pontos para cada nota fiscal emitida para CNPJs listados no Cadastro de Empresas Inidôneas (CEIS).


2. **Risco Jurídico (Máx. -400 pts):**
* Métrica: Processos ativos e condenações listadas no banco de dados do TSE (Ficha Limpa).


3. **Ineficiência (Máx. -150 pts):**
* Métrica: Percentual de faltas não justificadas em sessões deliberativas (plenário).


4. **Incoerência Discursiva (Máx. -150 pts):**
* Métrica: Divergência documentada entre a cartilha da Frente Parlamentar/Discurso de Redes Sociais do candidato e seu voto real em projetos de lei cruciais.



---

## 5. Diretrizes de Design e UX/UI (O Portal Cidadão)

A interface deve ser projetada com foco absoluto em dispositivos móveis (*Mobile-First*), focando em clareza, neutralidade e impacto visual instantâneo.

* **Página Inicial (Home):** Minimalista. Semelhante à página inicial do Google. Apenas a marcação do projeto e uma barra de busca robusta (com autocompletar inteligente) para o nome do candidato.
* **O Velocímetro (Hero Section):** No perfil do candidato, o Score deve ser o elemento central. Utilizar uma escala semântica universal:
* **Verde (800 - 1000):** Risco Baixo / Alta Integridade.
* **Amarelo (500 - 799):** Alerta / Integridade Mediana.
* **Vermelho (0 - 499):** Risco Crítico / Baixa Integridade.


* **Cards de Justificativa:** Logo abaixo do Score, cards expansíveis devem listar cirurgicamente *onde* os pontos foram perdidos (Ex: "⚠️ -100 pts: Contratação de Empresa Inidônea").
* **Painel "Discurso x Prática":** Uma tabela simples comparando lado a lado: "O que ele defende nas redes" vs "Como ele votou na Câmara".

---

## 6. Planejamento Ágil (Roadmap de Sprints)

O projeto será executado em 4 Sprints (ciclos de 2 semanas), visando o lançamento em tempo hábil para as eleições.

### Sprint 1: Fundação de Dados e Governança

* Setup do repositório e infraestrutura.
* Desenvolvimento dos extratores da Câmara (com paginação e tratamento de limites).
* Geração de credenciais seguras para a API da Transparência.
* *Entregável:* Geração automatizada da base de deputados e consolidação de gastos brutos do ano vigente.

### Sprint 2: O Motor Lógico (Malha Fina)

* Integração do Extrator de Emendas e API de Sanções.
* Desenvolvimento da lógica matemática de dedução fiscal e de assiduidade.
* *Entregável:* Cálculo real do Score parcial rodando autonomamente e cruzando CNPJs suspeitos.

### Sprint 3: O Polígrafo e Frontend Base

* Criação da interface de usuário (Home, Busca, Perfil).
* Desenvolvimento do script de cruzamento de votos vs. frentes parlamentares.
* *Entregável:* Primeira versão navegável do site (ambiente de homologação) exibindo os dados gerados na Sprint 2.

### Sprint 4: Inteligência, Polimento e Lançamento

* Integração do módulo de IA para análise de temas em notícias/redes sociais.
* Otimização final de desempenho e acessibilidade móvel.
* Configuração do CI/CD (atualização automática do site quando os dados mudam).
* *Entregável:* Lançamento oficial da plataforma (Go-Live).

---