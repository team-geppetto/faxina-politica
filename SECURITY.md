# Segurança e integridade dos dados

Este projeto não tem banco de dados em produção nem autenticação de usuário — é um site
estático (JAMstack) que lê `data/*.json` gerados por um pipeline de ETL. A superfície de
ataque relevante não é "invadir o servidor", é **alguém alterar o dado ou o score exibido**.
Este documento explica os controles que existem hoje e o que falta (ação do mantenedor, não
do código) antes de um lançamento público.

## Como reportar um problema

- **Erro/inconsistência num dado exibido** (ex.: valor errado, deputado com dado incorreto):
  abra uma *issue* pública descrevendo o dado, o deputado/senador/UF afetado e, se possível,
  o link da fonte oficial correta. Como os dados vêm de terceiros (Câmara, Senado, TSE, CGU),
  divergências às vezes são da própria fonte — a aba **Metodologia** do portal documenta essas
  limitações conhecidas.
- **Vulnerabilidade de segurança** (ex.: XSS no frontend, injeção em algum script de ETL):
  prefira reportar de forma privada antes de abrir uma issue pública — veja o e-mail de
  contato no `README.md`. Não há dado de usuário/sessão em risco (o site não tem login), mas
  uma falha de XSS ainda pode ser usada para desfigurar a página exibida a visitantes.

## Modelo de integridade dos dados

**Princípio central: só o pipeline escreve `data/`.** Nenhum arquivo em `data/*.json` é
editado à mão — todos são gerados deterministicamente por `backend/poligrafo_politico/*.py`
(`io.write_json`: UTF-8, `indent=2`, `sort_keys=True`, gravação atômica via arquivo
temporário + `os.replace`). Isso significa que, para alterar um score ou um dado publicado,
seria preciso alterar o **código do pipeline** — que é público e versionado — não um arquivo
de dado isolado.

Controles concretos, hoje:

1. **Volume somente leitura na borda**: o container `frontend` (nginx) monta `./data` como
   `:ro` (read-only) — o processo que serve o site **não tem permissão de escrita** em
   `data/`, só o `worker`/pipeline tem.
2. **`data/*.json` é gitignored** (saída de ETL, nunca versionada) — ver `.gitignore`. Isso
   evita a tentação de "só editar o JSON direto" num PR: não há JSON de dado para editar no
   repositório, só código.
3. **Manifesto de checksums** (`write-checksums` /
   `backend/poligrafo_politico/checksums.py`): grava `data/CHECKSUMS.sha256` com o SHA-256
   dos artefatos consolidados (`database.json`, `database_senado.json`, `president.json`) no
   formato padrão do `sha256sum`. Qualquer pessoa pode baixar um artefato publicado e o
   manifesto e conferir com `sha256sum -c CHECKSUMS.sha256` (Linux) ou
   `shasum -a 256 -c CHECKSUMS.sha256` (macOS) — sem instalar nada, sem depender deste
   projeto continuar no ar.
4. **Testes automatizados** (`pytest`, sem chamadas a APIs reais — ver `CLAUDE.md`) cobrem a
   matemática do score, normalização e casamento de fontes; `ruff` cobre estilo/erros comuns.
   Rodam em CI (`.github/workflows/ci.yml`) a cada push/PR.

## O que falta (ação do mantenedor no host remoto)

O código sozinho **não impede** alguém com acesso de escrita ao repositório de alterar a
lógica do score num commit direto à `main`. Isso é resolvido em configuração do
GitHub/host, não em código — antes de um lançamento público, o mantenedor deveria:

- **Ativar branch protection na `main`**: exigir Pull Request (sem push direto), exigir que
  o check de CI (`.github/workflows/ci.yml`) esteja verde, exigir revisão de pelo menos 1
  outra pessoa antes de mergear.
- **Exigir assinatura de commits (opcional, mais rigoroso)**: reduz o risco de um commit
  falsificando a autoria de outra pessoa.
- **Rotacionar qualquer chave de API que já tenha existido em texto puro fora do
  `.env`** (ex.: se um arquivo de credencial chegou a ficar num diretório sincronizado por
  nuvem antes deste repositório existir formalmente) — o `.env` é git-ignored e é o único
  lugar onde segredos devem viver; ver `.env.example`.

## Escopo desta política

Isto cobre o **código e os dados publicados**. Não é uma auditoria de segurança formal do
Docker/nginx/dependências de terceiros — recomenda-se rodar `docker compose build` com
imagens-base atualizadas periodicamente e observar avisos de `npm audit`/`pip-audit`.
