
---

## 👥 A Estrutura da Equipe (O "Dream Team" Cívico)

Para rodar as Sprints que planejamos, a equipe ideal ("Squad") deve ter entre 3 a 5 pessoas. Se o projeto for voluntário, esses papéis podem ser acumulados.

### 1. Liderança e Visão

* **Product Owner (PO):** Você. É quem define as regras do Score, garante que o projeto se mantenha apartidário, valida os pesos matemáticos e prioriza o que entra ou sai de cada Sprint.
* **Tech Lead / Scrum Master:** O guardião da arquitetura. Toma as decisões de como o GitHub Actions vai rodar, gerencia as chaves de API e remove os bloqueios técnicos da equipe.

### 2. Engenharia e Dados (Backend)

* **Engenheiro de Dados (Python):** O "operário" das APIs. Focado em escrever os scripts de extração, lidar com *rate limits*, paginação, manipulação de JSONs e construir o `database.json`.
* **Especialista em IA / Prompt Engineer (Meio período):** Responsável por afinar as chamadas para os modelos de IA de baixo custo, garantindo que a análise de sentimento das notícias e redes sociais não sofra alucinações.

### 3. Experiência e Interface (Frontend e Design)

* **Designer UX/UI:** Focado na jornada do eleitor. Responsável por traduzir os dados complexos em gráficos e cores intuitivas.
* **Desenvolvedor Frontend (Next.js / Astro):** O construtor do site. Transforma o *design* e o `database.json` em uma página estática veloz e responsiva.

---

## 🎨 Diretrizes para os Wireframes (Esboços da Interface)

O design do Polígrafo Político precisa transmitir três sentimentos imediatos: **credibilidade, neutralidade e urgência**. Como 80% do tráfego eleitoral ocorre via celular, os wireframes devem nascer obrigatoriamente no formato *Mobile-First*.

Entregue estas diretrizes ao seu Designer UX/UI para iniciar os rabiscos (no Figma, Miro ou até no papel):

### Regras Visuais de Ouro

1. **Cores Neutras na Interface:** O fundo do site e os menus devem ser em tons de cinza, branco e preto. Cores partidárias (vermelho puro, azul, amarelo vivo) devem ser **estritamente evitadas** na estrutura do site para não acusarem viés.
2. **Cores Semânticas APENAS nos Dados:** Use as cores universais de semáforo exclusivamente para julgar o comportamento do político:
* **Verde (#22C55E):** Coerência, economia, assiduidade.
* **Amarelo (#EAB308):** Atenção, gastos acima da média.
* **Vermelho Escuro (#B91C1C):** Alerta grave, sanções, processos judiciais.



### Estrutura das Telas Principais (Wireframe Básico)

#### Tela 1: A Home (Busca Direta)

A inspiração é a página inicial do Google. O usuário não quer ler um manifesto; ele quer pesquisar o candidato.

* **Topo:** Logotipo limpo do Polígrafo Político.
* **Centro:** Barra de busca grande e arredondada ("Digite o nome do candidato ou partido...").
* **Ação:** Funcionalidade de *auto-complete* exibindo a foto redonda do candidato, nome de urna e sigla do partido assim que o usuário digita as primeiras três letras.

#### Tela 2: O Perfil do Candidato (A "Página de Destino")

Esta é a tela mais importante do projeto. A hierarquia da informação deve ser fatal.

| Seção | Elementos Visuais no Wireframe |
| --- | --- |
| **Cabeçalho (Identidade)** | Foto oficial (circular), Nome de Urna, Partido, Estado, Tag "Pré-Candidato 2026". |
| **O Hero (O Score Central)** | Um grande velocímetro ou medidor circular em destaque absoluto (0 a 1000). A cor do medidor muda de acordo com a nota. Abaixo, a classificação em texto (Ex: "Risco Alto", "Integridade Mediana"). |
| **Cards de Dedução (Por que perdeu pontos?)** | Uma lista vertical em blocos sanfonados (acordeão). Mostra ícones de alerta e o valor deduzido. Clicando, o bloco expande mostrando a prova (Ex: Link da nota fiscal ou CNPJ sancionado). |
| **Termômetro de Coerência** | Duas colunas lado a lado: "Discurso" (ícone de megafone) vs. "Votos" (ícone de urna). Linhas ligando os temas. Se divergir, uma linha pontilhada vermelha com a etiqueta "Incoerente". |
| **Gráfico Fiscal** | Um gráfico de barras simples comparando a barra do Deputado (ex: R$ 350 mil) com a barra da Média da Câmara (ex: R$ 200 mil). |

#### Tela 3: Metodologia e Transparência

Uma página secundária acessível no rodapé.

* **Conteúdo:** Explicação em texto simples e visual sobre a fórmula matemática, links para as APIs do governo e o link para o repositório no GitHub para desenvolvedores auditarem o código.

---