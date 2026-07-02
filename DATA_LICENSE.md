# Licença dos dados gerados

Esta licença cobre os **artefatos de dados gerados** por este projeto — os arquivos
`data/*.json` produzidos pelo pipeline de ETL (`database.json`, `database_senado.json`,
`president.json`, `voting_analysis.json`, `insights*.json`, os shards de
`data/electoral/`, `data/propositions/`, `data/votes*/` etc.), a compilação do **Score de
Integridade** e as demais tabelas/rankings derivados. O **código** que gera esses dados
tem licença própria — ver [`LICENSE`](LICENSE) (MIT).

## Licença: Creative Commons Atribuição 4.0 Internacional (CC BY 4.0)

Você pode copiar, redistribuir, adaptar, cruzar e usar comercialmente estes dados,
**desde que credite**:

1. **Este projeto** — "Score dos Políticos (Team-Geppetto)", com link para o repositório;
2. **As fontes públicas originais** que o projeto consolida:
   - Câmara dos Deputados — [Dados Abertos](https://dadosabertos.camara.leg.br/)
   - Senado Federal — [Dados Abertos](https://legis.senado.leg.br/dadosabertos/)
   - Tribunal Superior Eleitoral (TSE) — [Dados Abertos](https://dadosabertos.tse.jus.br/) e
     [DivulgaCandContas](https://divulgacandcontas.tse.jus.br/)
   - Controladoria-Geral da União (CGU) — [Portal da Transparência](https://portaldatransparencia.gov.br/)

Texto completo da licença: <https://creativecommons.org/licenses/by/4.0/legalcode.pt>

## Por que essa escolha

O **Decreto nº 8.777/2016** (Política de Dados Abertos do Poder Executivo Federal) define
"dados abertos" como dados sob **licença aberta que exige apenas atribuição de autoria/fonte**
para reuso, cruzamento e redistribuição livres. A CC BY 4.0 é a forma mais direta de
manter essa mesma regra sobre os dados **derivados/compilados** por este projeto — sem
adicionar restrição nenhuma além da já praticada pelas fontes originais.

## O que isso NÃO cobre

- Os dados **brutos** de cada órgão (antes de qualquer processamento deste projeto)
  continuam sob a política de dados abertos de cada fonte original — consulte-a
  diretamente se for reusar o dado bruto, não a compilação.
- Marcas/logos de terceiros (ex.: `data/logos/`) não estão sob esta licença.

## Isenção de responsabilidade

Os dados são gerados automaticamente a partir de fontes públicas e podem conter
inconsistências de origem, atraso de atualização ou lacunas documentadas na aba
Metodologia do portal e em [`SECURITY.md`](SECURITY.md). Este projeto não se responsabiliza
por decisões tomadas com base nestes dados sem conferência na fonte oficial — **sempre
cite o link da fonte original ao lado de qualquer reuso**.
