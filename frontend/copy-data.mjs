// Copies the generated database.json into public/data so Vite serves it in dev
// and bundles it on build. The Docker image instead mounts ./data at runtime,
// but this keeps `npm run dev` working straight from the repo.
import { copyFile, cp, mkdir, access } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = resolve(here, "..", "data", "database.json");
const targetDir = resolve(here, "public", "data");
const target = resolve(targetDir, "database.json");

try {
  await access(source);
} catch {
  console.warn(
    `[copy-data] ${source} not found. Run the ETL pipeline (build-database) first; ` +
      "the app will show a friendly error until data exists.",
  );
  process.exit(0);
}

await mkdir(targetDir, { recursive: true });
await copyFile(source, target);
console.log(`[copy-data] database.json -> public/data/database.json`);

// Base do Senado (FEAT-04/FEAT-36) — perfil completo por cargo, servida em paralelo.
const senadoSource = resolve(here, "..", "data", "database_senado.json");
try {
  await access(senadoSource);
  await copyFile(senadoSource, resolve(targetDir, "database_senado.json"));
  console.log(`[copy-data] database_senado.json -> public/data/database_senado.json`);
} catch {
  console.warn(`[copy-data] ${senadoSource} not found; a aba/seletor do Senado ficará indisponível.`);
}

// Perfil factual do Presidente (FEAT-36 — sem score, arquivo único).
const presidentSource = resolve(here, "..", "data", "president.json");
try {
  await access(presidentSource);
  await copyFile(presidentSource, resolve(targetDir, "president.json"));
  console.log(`[copy-data] president.json -> public/data/president.json`);
} catch {
  console.warn(`[copy-data] ${presidentSource} not found; a aba Presidente ficará indisponível.`);
}

// GeoJSON das UFs para o mapa do Brasil (servido estaticamente como o database).
const geoSource = resolve(here, "..", "data", "geo", "br-states.geojson");
try {
  await access(geoSource);
  const geoDir = resolve(targetDir, "geo");
  await mkdir(geoDir, { recursive: true });
  await copyFile(geoSource, resolve(geoDir, "br-states.geojson"));
  console.log(`[copy-data] br-states.geojson -> public/data/geo/br-states.geojson`);
} catch {
  console.warn(`[copy-data] ${geoSource} not found; o mapa do Brasil ficará indisponível em dev.`);
}

// Cards de insights da landing (arquivo editável) — Câmara e Senado.
for (const name of ["insights.json", "insights_senado.json"]) {
  const insightsSource = resolve(here, "..", "data", name);
  try {
    await access(insightsSource);
    await copyFile(insightsSource, resolve(targetDir, name));
    console.log(`[copy-data] ${name} -> public/data/${name}`);
  } catch {
    console.warn(`[copy-data] ${insightsSource} not found; destaques desse cargo ficam ocultos.`);
  }
}

// Logos do movimento (marca Team Geppetto).
const logos = ["TEAM-GEPPETTO.png"];
const logoDir = resolve(targetDir, "logos");
await mkdir(logoDir, { recursive: true });
for (const logo of logos) {
  const logoSource = resolve(here, "..", "data", "logos", logo);
  try {
    await access(logoSource);
    await copyFile(logoSource, resolve(logoDir, logo));
    console.log(`[copy-data] ${logo} -> public/data/logos/${logo}`);
  } catch {
    console.warn(`[copy-data] ${logoSource} not found; logo ficará indisponível em dev.`);
  }
}

// Camada eleitoral (FEAT-04 Fase 2) — index + shards por cargo/UF, copiados recursivamente.
const electoralSource = resolve(here, "..", "data", "electoral");
try {
  await access(electoralSource);
  await cp(electoralSource, resolve(targetDir, "electoral"), { recursive: true });
  console.log(`[copy-data] electoral/ -> public/data/electoral/`);
} catch {
  console.warn(`[copy-data] ${electoralSource} not found; a aba Eleição ficará indisponível em dev.`);
}

// Histórico de votação nominal por parlamentar — um arquivo por id, servido sob demanda.
for (const name of ["votes", "votes_senado"]) {
  const votesSource = resolve(here, "..", "data", name);
  try {
    await access(votesSource);
    await cp(votesSource, resolve(targetDir, name), { recursive: true });
    console.log(`[copy-data] ${name}/ -> public/data/${name}/`);
  } catch {
    console.warn(`[copy-data] ${votesSource} not found; histórico de votos ficará indisponível em dev.`);
  }
}

// Fotos locais dos deputados (download_photos.py) — servidas em /photos/<id>.jpg,
// mesmo path relativo usado por Avatar.tsx. No Docker isso vem de um volume
// montado (nginx.conf); aqui é preciso copiar para o build estático (Pages).
const photosSource = resolve(here, "..", "data", "photos");
try {
  await access(photosSource);
  await cp(photosSource, resolve(here, "public", "photos"), { recursive: true });
  console.log(`[copy-data] photos/ -> public/photos/`);
} catch {
  console.warn(`[copy-data] ${photosSource} not found; fotos locais indisponíveis (fallback remoto ativa).`);
}
