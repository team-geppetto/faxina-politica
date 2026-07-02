# Frontend — Polígrafo Político

SPA em **React + TypeScript + Vite**, gráficos com **Recharts**. Consome
`data/database.json` (gerado pelo pipeline ETL) e não tem backend próprio.

## Rodar em Docker (recomendado)

A partir da raiz do repositório:

```bash
# Produção (build + nginx) em http://localhost:8080
docker compose up --build frontend

# Dev com hot-reload em http://localhost:5173
docker compose --profile dev up frontend-dev
```

O serviço `frontend` monta `../data` como volume somente-leitura em
`/usr/share/nginx/html/data`, então rerodar o pipeline atualiza o site sem
rebuild.

## Rodar local (sem Docker)

```bash
npm install
npm run dev      # copia ../data/database.json e sobe o Vite
npm run build    # type-check (tsc) + bundle estático em dist/
```

`npm run copy-data` copia `../data/database.json` para `public/data/`.

## Estrutura

- `src/lib/` — carga de dados, filtros, derivações por partido, cores/formatação.
- `src/components/` — Header, filtros, cards, velocímetro (gauge), modal de detalhe.
- `src/components/charts/` — distribuição de score, score/gasto por partido e
  dispersão clusterizada por partido (Recharts).

## Funcionalidades

- Busca + filtros por partido, UF, faixa semântica (verde/amarelo/vermelho) e ordenação.
- Velocímetro do Score de Integridade (0–1000) com a quebra pelos quatro pilares
  (fiscal, jurídico, ineficiência, incoerência).
- Fotos dos deputados (com fallback) e perfil detalhado por deputado.
- Análise por partido e dispersão integridade × gasto clusterizada por partido.
