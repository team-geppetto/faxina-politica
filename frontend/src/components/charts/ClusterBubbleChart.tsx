import { type CSSProperties, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { Deputy } from "../../types";
import { Avatar } from "../Avatar";
import { paletteColor } from "../../lib/colors";
import { chartColors, useTheme } from "../../lib/theme";
import {
  SPECTRUM_COLORS,
  SPECTRUM_LABELS,
  SPECTRUM_ORDER,
  type Spectrum,
  spectrumOf,
} from "../../lib/spectrum";
import { fmtCompactCurrency, fmtCurrency, fmtNumber, fmtPercent } from "../../lib/format";
import { useOffice } from "../../lib/office";
import { AnimatedNumber } from "../AnimatedNumber";
import { FitText } from "../FitText";
import { type PackCircle, bounds, packSiblings } from "../../lib/pack";

type GroupBy = "party" | "state" | "spectrum";

const GROUP_OPTIONS: { id: GroupBy; label: string }[] = [
  { id: "party", label: "Partido" },
  { id: "state", label: "Estado" },
  { id: "spectrum", label: "Orientação" },
];

// Pódio dos maiores gastões: ouro, prata, bronze.
const MEDALS = [
  { emoji: "🥇", color: "#FFD700" },
  { emoji: "🥈", color: "#C0C0C0" },
  { emoji: "🥉", color: "#CD7F32" },
];

const R_MIN = 13;
const R_MAX = 44;
const PAD = 24; // espaço para a animação de flutuação e as medalhas
const CALLOUT_W = 248;

/** Custo público anual estimado (com gabinete e auxílio-moradia). */
function publicCost(d: Deputy): number {
  return (
    d.compensation.estimated_public_cost?.annual_max_with_office_and_housing ??
    d.fiscal.total_net_expenses ??
    0
  );
}

/** Animação de flutuação dessincronizada e determinística por deputado. */
function floatStyle(id: number): CSSProperties {
  const duration = 5 + (id % 5); // 5–9s
  const delay = (id % 13) / 3; // 0–4s, negativo p/ já começar em movimento
  return {
    animationDuration: `${duration}s`,
    animationDelay: `-${delay.toFixed(2)}s`,
  };
}

interface Bubble extends PackCircle {
  deputy: Deputy;
  cost: number;
}

interface Cluster {
  key: string;
  label: string;
  color: string;
  bubbles: Bubble[];
  count: number;
  total: number;
  box: ReturnType<typeof bounds>;
}

interface Podiumist {
  deputy: Deputy;
  cost: number;
}

function clusterMeta(by: GroupBy, d: Deputy): { key: string; label: string; color: string } {
  if (by === "spectrum") {
    const s = spectrumOf(d.party);
    return { key: s, label: SPECTRUM_LABELS[s], color: SPECTRUM_COLORS[s] };
  }
  const key = by === "party" ? d.party : d.state;
  return { key, label: key, color: paletteColor(key) };
}

// --- Mapa geográfico do Brasil (GeoJSON real das UFs, servido de data/geo) ---
type Ring = [number, number][];
interface GeoFeature {
  properties: { sigla: string; name: string };
  geometry:
    | { type: "Polygon"; coordinates: Ring[] }
    | { type: "MultiPolygon"; coordinates: Ring[][] };
}
interface GeoCollection {
  features: GeoFeature[];
}

const MAP_W = 1000;

let geoCache: GeoCollection | null = null;
let geoPromise: Promise<GeoCollection> | null = null;

/** Carrega (uma vez) o GeoJSON das UFs servido estaticamente em `data/geo`. */
function loadBrazilGeo(): Promise<GeoCollection> {
  if (geoCache) return Promise.resolve(geoCache);
  if (!geoPromise) {
    geoPromise = fetch("data/geo/br-states.geojson")
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((j: GeoCollection) => {
        geoCache = j;
        return j;
      });
  }
  return geoPromise;
}

function polygonsOf(f: GeoFeature): Ring[][] {
  return f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates;
}

interface Projection {
  project: (lon: number, lat: number) => [number, number];
  width: number;
  height: number;
}

/** Projeção equiretangular simples (lon×cos(latMédia)), ajustada à coleção. */
function buildProjection(fc: GeoCollection): Projection {
  let minLon = Infinity;
  let minLat = Infinity;
  let maxLon = -Infinity;
  let maxLat = -Infinity;
  for (const f of fc.features) {
    for (const poly of polygonsOf(f)) {
      for (const ring of poly) {
        for (const [lon, lat] of ring) {
          if (lon < minLon) minLon = lon;
          if (lon > maxLon) maxLon = lon;
          if (lat < minLat) minLat = lat;
          if (lat > maxLat) maxLat = lat;
        }
      }
    }
  }
  const k = Math.cos((((minLat + maxLat) / 2) * Math.PI) / 180);
  const scale = MAP_W / ((maxLon - minLon) * k);
  const height = (maxLat - minLat) * scale;
  return {
    project: (lon, lat) => [(lon - minLon) * k * scale, (maxLat - lat) * scale],
    width: MAP_W,
    height,
  };
}

function featurePath(f: GeoFeature, project: Projection["project"]): string {
  let d = "";
  for (const poly of polygonsOf(f)) {
    for (const ring of poly) {
      ring.forEach(([lon, lat], i) => {
        const [x, y] = project(lon, lat);
        d += `${i ? "L" : "M"}${x.toFixed(1)} ${y.toFixed(1)}`;
      });
      d += "Z";
    }
  }
  return d;
}

/** Caixa delimitadora projetada de um estado (para centrar e dimensionar o cluster). */
function featureBox(f: GeoFeature, project: Projection["project"]) {
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;
  for (const poly of polygonsOf(f)) {
    for (const ring of poly) {
      for (const [lon, lat] of ring) {
        const [x, y] = project(lon, lat);
        if (x < minX) minX = x;
        if (x > maxX) maxX = x;
        if (y < minY) minY = y;
        if (y > maxY) maxY = y;
      }
    }
  }
  return {
    cx: (minX + maxX) / 2,
    cy: (minY + maxY) / 2,
    w: maxX - minX,
    h: maxY - minY,
  };
}

function hexToRgba(hex: string, a: number): string {
  const h = hex.replace("#", "");
  const r = parseInt(h.slice(0, 2), 16);
  const g = parseInt(h.slice(2, 4), 16);
  const b = parseInt(h.slice(4, 6), 16);
  return `rgba(${r},${g},${b},${a.toFixed(3)})`;
}

type MapMode = "spending" | "orientation";

/** Cor da UF: heatmap de gasto (vermelho) ou da orientação dominante do estado. */
function stateFill(cluster: Cluster | undefined, mode: MapMode, maxTotal: number): string {
  if (!cluster) return mode === "spending" ? "rgba(239,68,68,0.05)" : "rgba(148,163,184,0.07)";
  if (mode === "spending") {
    return `rgba(239,68,68,${(0.1 + 0.62 * (cluster.total / maxTotal)).toFixed(3)})`;
  }
  const counts: Record<Spectrum, number> = { left: 0, center: 0, right: 0, unknown: 0 };
  for (const b of cluster.bubbles) counts[spectrumOf(b.deputy.party)] += 1;
  const dominant = SPECTRUM_ORDER.reduce((a, s) => (counts[s] > counts[a] ? s : a), SPECTRUM_ORDER[0]);
  const share = counts[dominant] / cluster.bubbles.length;
  return hexToRgba(SPECTRUM_COLORS[dominant], 0.3 + 0.55 * share);
}

interface AggRow {
  label: string;
  count: number;
  total: number;
  color?: string;
}

/** Linhas agregadas de um estado (para o cartão exibido quando os clusters estão ocultos). */
function stateAggregate(cluster: Cluster, mode: MapMode, pluralLabel = "Deputados"): AggRow[] {
  if (mode === "spending") {
    return [{ label: pluralLabel, count: cluster.count, total: cluster.total }];
  }
  const agg: Record<Spectrum, { count: number; total: number }> = {
    left: { count: 0, total: 0 },
    center: { count: 0, total: 0 },
    right: { count: 0, total: 0 },
    unknown: { count: 0, total: 0 },
  };
  for (const b of cluster.bubbles) {
    const s = spectrumOf(b.deputy.party);
    agg[s].count += 1;
    agg[s].total += b.cost;
  }
  return SPECTRUM_ORDER.filter((s) => agg[s].count > 0)
    .map((s) => ({
      label: SPECTRUM_LABELS[s],
      count: agg[s].count,
      total: agg[s].total,
      color: SPECTRUM_COLORS[s],
    }))
    .sort((a, b) => b.total - a.total); // maior gasto primeiro
}

interface Zoom {
  k: number;
  x: number;
  y: number;
}
const ZOOM_MIN = 1;
const ZOOM_MAX = 14;
const clampK = (k: number) => Math.min(ZOOM_MAX, Math.max(ZOOM_MIN, k));

/** Top-3 maiores gastões do recorte (global, independente do agrupamento). */
function topSpenders(deputies: Deputy[]): { podium: Podiumist[]; topRank: Map<number, number> } {
  const withCost = deputies
    .map((deputy) => ({ deputy, cost: publicCost(deputy) }))
    .filter((d) => d.cost > 0)
    .sort((a, b) => b.cost - a.cost);
  const podium = withCost.slice(0, MEDALS.length);
  const topRank = new Map<number, number>();
  podium.forEach((d, i) => topRank.set(d.deputy.id, i));
  return { podium, topRank };
}

/** Agrupa os deputados pelo critério escolhido, empacotando cada cluster. */
function buildClusters(deputies: Deputy[], by: GroupBy): Cluster[] {
  const withCost = deputies
    .map((deputy) => ({ deputy, cost: publicCost(deputy) }))
    .filter((d) => d.cost > 0);

  const maxCost = withCost.reduce((m, d) => Math.max(m, d.cost), 1);
  const radius = (cost: number) => R_MIN + (R_MAX - R_MIN) * Math.sqrt(cost / maxCost);

  const groups = new Map<string, { meta: ReturnType<typeof clusterMeta>; items: Bubble[] }>();
  for (const { deputy, cost } of withCost) {
    const meta = clusterMeta(by, deputy);
    const entry = groups.get(meta.key) ?? { meta, items: [] };
    entry.items.push({ deputy, cost, r: radius(cost), x: 0, y: 0 });
    groups.set(meta.key, entry);
  }

  const clusters: Cluster[] = [];
  for (const { meta, items } of groups.values()) {
    items.sort((a, b) => b.r - a.r); // maior no centro
    packSiblings(items);
    clusters.push({
      key: meta.key,
      label: meta.label,
      color: meta.color,
      bubbles: items,
      count: items.length,
      total: items.reduce((s, b) => s + b.cost, 0),
      box: bounds(items),
    });
  }

  if (by === "spectrum") {
    clusters.sort(
      (a, b) =>
        SPECTRUM_ORDER.indexOf(a.key as Spectrum) - SPECTRUM_ORDER.indexOf(b.key as Spectrum),
    );
  } else {
    clusters.sort((a, b) => b.total - a.total);
  }
  return clusters;
}

/** SVG content of a single bubble: circular photo with graceful fallbacks. */
function BubbleImage({
  deputy,
  r,
  color,
  clipId,
}: {
  deputy: Deputy;
  r: number;
  color: string;
  clipId: string;
}) {
  const sources = [`photos/${deputy.id}.jpg`, deputy.photo_url ?? ""].filter(Boolean);
  const [index, setIndex] = useState(0);
  useEffect(() => setIndex(0), [deputy.id]);

  if (index >= sources.length) {
    const initials = deputy.name
      .split(/\s+/)
      .slice(0, 2)
      .map((w) => w[0] ?? "")
      .join("")
      .toUpperCase();
    return (
      <>
        <circle r={r} fill={color} fillOpacity={0.9} />
        <text textAnchor="middle" dominantBaseline="central" fontSize={r * 0.7} fill="#fff">
          {initials}
        </text>
      </>
    );
  }

  return (
    <>
      <clipPath id={clipId}>
        <circle r={r} />
      </clipPath>
      <image
        href={sources[index]}
        x={-r}
        y={-r}
        width={2 * r}
        height={2 * r}
        clipPath={`url(#${clipId})`}
        preserveAspectRatio="xMidYMid slice"
        onError={() => setIndex((v) => v + 1)}
      />
    </>
  );
}

interface Hover {
  deputy: Deputy;
  cost: number;
  rank: number | undefined;
  x: number;
  y: number;
}

interface BubbleHandlers {
  topRank: Map<number, number>;
  idPrefix: string;
  onSelect: (d: Deputy) => void;
  onEnter: (d: Deputy, cost: number, rank: number | undefined) => (e: React.MouseEvent) => void;
  onLeave: () => void;
}

/** Renderiza as bolhas (deputados) de um cluster — reusado no carrossel e no mapa. */
function BubbleField({ cluster, topRank, idPrefix, onSelect, onEnter, onLeave }: BubbleHandlers & {
  cluster: Cluster;
}) {
  return (
    <>
      {cluster.bubbles.map((b, i) => {
        const rank = topRank.get(b.deputy.id);
        const medal = rank != null ? MEDALS[rank] : null;
        const clipId = `clip-${idPrefix}-${cluster.key}-${b.deputy.id}`.replace(
          /[^a-zA-Z0-9_-]/g,
          "_",
        );
        const badgeR = Math.max(9, b.r * 0.42);
        return (
          <g
            key={b.deputy.id}
            transform={`translate(${b.x} ${b.y})`}
            className={medal ? "bubble bubble-medal" : "bubble"}
            style={{ ["--in-delay" as string]: `${Math.min(i, 40) * 0.018}s` } as CSSProperties}
            onClick={() => onSelect(b.deputy)}
            onMouseEnter={onEnter(b.deputy, b.cost, rank)}
            onMouseLeave={onLeave}
          >
            <g className="bubble-float" style={floatStyle(b.deputy.id)}>
              <g className="bubble-pop">
                <circle r={b.r} fill={cluster.color} fillOpacity={0.25} />
                <BubbleImage deputy={b.deputy} r={b.r} color={cluster.color} clipId={clipId} />
                <circle
                  r={b.r}
                  fill="none"
                  stroke={medal ? medal.color : cluster.color}
                  strokeWidth={medal ? 3.5 : 1.5}
                  strokeOpacity={medal ? 1 : 0.7}
                />
                {medal && (
                  <g transform={`translate(${b.r * 0.62} ${-b.r * 0.62})`}>
                    <circle r={badgeR} fill="#fff" stroke={medal.color} strokeWidth={2} />
                    <text textAnchor="middle" dominantBaseline="central" fontSize={badgeR * 1.15}>
                      {medal.emoji}
                    </text>
                  </g>
                )}
              </g>
            </g>
          </g>
        );
      })}
    </>
  );
}

/** Painel do mapa do Brasil: silhueta geográfica real (GeoJSON) + clusters por UF. */
function BrazilMap({ clusters, handlers }: { clusters: Cluster[]; handlers: BubbleHandlers }) {
  const office = useOffice();
  const [geo, setGeo] = useState<GeoCollection | null>(geoCache);
  const [err, setErr] = useState<string | null>(null);
  const [mode, setMode] = useState<MapMode>("spending");
  const [showClusters, setShowClusters] = useState(true);
  const [zoom, setZoom] = useState<Zoom>({ k: 1, x: 0, y: 0 });
  const [labelPos, setLabelPos] = useState<{ sigla: string; x: number; y: number }[]>([]);
  const svgRef = useRef<SVGSVGElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let alive = true;
    loadBrazilGeo()
      .then((g) => alive && setGeo(g))
      .catch((e: Error) => alive && setErr(e.message));
    return () => {
      alive = false;
    };
  }, []);

  const byUf = useMemo(() => new Map(clusters.map((c) => [c.key, c])), [clusters]);
  const maxTotal = clusters.reduce((m, c) => Math.max(m, c.total), 1);
  const proj = useMemo(() => (geo ? buildProjection(geo) : null), [geo]);

  // Auto-zoom: ao filtrar até um único estado, enquadra esse estado; senão, Brasil inteiro.
  useEffect(() => {
    if (!proj || !geo) return;
    if (clusters.length === 1) {
      const f = geo.features.find((ff) => ff.properties.sigla === clusters[0].key);
      if (f) {
        const b = featureBox(f, proj.project);
        const pad = 1.4;
        const k = clampK(Math.min(proj.width / (b.w * pad), proj.height / (b.h * pad)));
        setZoom({ k, x: proj.width / 2 - b.cx * k, y: proj.height / 2 - b.cy * k });
        return;
      }
    }
    setZoom({ k: 1, x: 0, y: 0 });
  }, [clusters, geo, proj]);

  // Zoom com a roda do mouse, centrado no cursor (listener não-passivo).
  useEffect(() => {
    const svg = svgRef.current;
    if (!svg || !proj) return;
    const onWheel = (e: WheelEvent) => {
      e.preventDefault();
      const rect = svg.getBoundingClientRect();
      const vx = ((e.clientX - rect.left) / rect.width) * proj.width;
      const vy = ((e.clientY - rect.top) / rect.height) * proj.height;
      const factor = e.deltaY < 0 ? 1.15 : 1 / 1.15;
      setZoom((z) => {
        const k = clampK(z.k * factor);
        const f = k / z.k;
        return { k, x: vx - (vx - z.x) * f, y: vy - (vy - z.y) * f };
      });
    };
    svg.addEventListener("wheel", onWheel, { passive: false });
    return () => svg.removeEventListener("wheel", onWheel);
  }, [proj]);

  // Posições (em pixels da tela) dos cartões agregados, mapeadas pelo CTM do SVG —
  // garante cartões HTML crisp e legíveis em qualquer nível de zoom.
  useLayoutEffect(() => {
    if (showClusters || !geo || !proj) {
      setLabelPos([]);
      return;
    }
    const compute = () => {
      const svg = svgRef.current;
      const cont = containerRef.current;
      if (!svg || !cont) return;
      const ctm = svg.getScreenCTM();
      if (!ctm) return;
      const cr = cont.getBoundingClientRect();
      const pts: { sigla: string; x: number; y: number }[] = [];
      for (const f of geo.features) {
        if (!byUf.has(f.properties.sigla)) continue;
        const b = featureBox(f, proj.project);
        const p = new DOMPoint(zoom.x + b.cx * zoom.k, zoom.y + b.cy * zoom.k).matrixTransform(ctm);
        pts.push({ sigla: f.properties.sigla, x: p.x - cr.left, y: p.y - cr.top });
      }
      setLabelPos(pts);
    };
    compute();
    window.addEventListener("resize", compute);
    return () => window.removeEventListener("resize", compute);
  }, [showClusters, zoom, proj, geo, byUf]);

  if (err) {
    return <p className="cluster-note">Não foi possível carregar o mapa do Brasil ({err}).</p>;
  }
  if (!geo || !proj) {
    return (
      <div className="map-loading">
        <div className="spinner" />
        <span>Carregando mapa do Brasil…</span>
      </div>
    );
  }

  const zoomByButton = (factor: number) =>
    setZoom((z) => {
      const k = clampK(z.k * factor);
      const f = k / z.k;
      const cx = proj.width / 2;
      const cy = proj.height / 2;
      return { k, x: cx - (cx - z.x) * f, y: cy - (cy - z.y) * f };
    });

  const startPan = (e: React.PointerEvent) => {
    if ((e.target as Element).closest(".bubble")) return; // não atrapalha clique/hover da bolha
    const rect = svgRef.current?.getBoundingClientRect();
    if (!rect) return;
    const start = { sx: e.clientX, sy: e.clientY, ox: zoom.x, oy: zoom.y };
    const move = (ev: PointerEvent) => {
      const dx = ((ev.clientX - start.sx) / rect.width) * proj.width;
      const dy = ((ev.clientY - start.sy) / rect.height) * proj.height;
      setZoom((z) => ({ ...z, x: start.ox + dx, y: start.oy + dy }));
    };
    const up = () => {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", up);
    };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", up);
  };

  return (
    <>
      <div className="map-toolbar">
        <div className="seg" role="group" aria-label="Cor do mapa">
          <button
            className={mode === "spending" ? "active" : ""}
            onClick={() => setMode("spending")}
            aria-pressed={mode === "spending"}
          >
            💰 Gasto
          </button>
          <button
            className={mode === "orientation" ? "active" : ""}
            onClick={() => setMode("orientation")}
            aria-pressed={mode === "orientation"}
          >
            🧭 Orientação
          </button>
        </div>
        <button
          className={showClusters ? "toggle-btn active" : "toggle-btn"}
          onClick={() => {
            handlers.onLeave();
            setShowClusters((v) => !v);
          }}
          aria-pressed={showClusters}
          title={
            showClusters
              ? `Ocultar bolhas (${office.plural.toLowerCase()})`
              : `Mostrar bolhas (${office.plural.toLowerCase()})`
          }
        >
          👥 Clusters {showClusters ? "ativos" : "ocultos"}
        </button>
        {mode === "spending" ? (
          <div className="map-legend">
            <span>menor</span>
            <i className="legend-grad" />
            <span>maior gasto público</span>
          </div>
        ) : (
          <div className="map-legend">
            {SPECTRUM_ORDER.map((s) => (
              <span key={s} className="legend-chip">
                <i style={{ background: SPECTRUM_COLORS[s] }} />
                {SPECTRUM_LABELS[s]}
              </span>
            ))}
          </div>
        )}
      </div>

      <div className="brazil-geo" ref={containerRef} onMouseLeave={handlers.onLeave}>
        <div className="zoom-controls">
          <button onClick={() => zoomByButton(1.4)} aria-label="Aproximar" title="Aproximar">
            ＋
          </button>
          <button onClick={() => zoomByButton(1 / 1.4)} aria-label="Afastar" title="Afastar">
            −
          </button>
          <button
            onClick={() => setZoom({ k: 1, x: 0, y: 0 })}
            aria-label="Brasil inteiro"
            title="Brasil inteiro"
          >
            ⤾
          </button>
        </div>

        <svg
          ref={svgRef}
          className="brazil-geo-svg"
          viewBox={`0 0 ${proj.width} ${proj.height.toFixed(0)}`}
          role="img"
          aria-label="Mapa do Brasil com os clusters por estado"
          onPointerDown={startPan}
        >
          <rect
            x={0}
            y={0}
            width={proj.width}
            height={proj.height}
            fill="transparent"
            style={{ pointerEvents: "all" }}
          />
          <g transform={`translate(${zoom.x.toFixed(1)} ${zoom.y.toFixed(1)}) scale(${zoom.k.toFixed(3)})`}>
            {/* Choropleth da UF (gasto ou orientação dominante). */}
            {geo.features.map((f) => {
              const cl = byUf.get(f.properties.sigla);
              return (
                <path
                  key={f.properties.sigla}
                  className="uf-path"
                  d={featurePath(f, proj.project)}
                  fill={stateFill(cl, mode, maxTotal)}
                >
                  <title>
                    {f.properties.name}
                    {cl ? ` — ${cl.count} dep. · ${fmtCompactCurrency(cl.total)}` : ""}
                  </title>
                </path>
              );
            })}

            {/* Sigla de cada estado (atrás das bolhas, só quando há clusters). */}
            {showClusters &&
              geo.features.map((f) => {
                const b = featureBox(f, proj.project);
                return (
                  <text key={`l-${f.properties.sigla}`} className="uf-label" x={b.cx} y={b.cy}>
                    {f.properties.sigla}
                  </text>
                );
              })}

            {/* Cluster de bolhas de cada UF, centrado e dimensionado para caber no estado. */}
            {showClusters &&
              geo.features.map((f) => {
                const cl = byUf.get(f.properties.sigla);
                if (!cl) return null;
                const b = featureBox(f, proj.project);
                const target = Math.max(58, Math.min(Math.min(b.w, b.h) * 0.95, 210));
                const dim = Math.max(cl.box.width, cl.box.height, 1);
                const s = Math.min(target / dim, 3);
                const bx = cl.box.minX + cl.box.width / 2;
                const by = cl.box.minY + cl.box.height / 2;
                return (
                  <g
                    key={`c-${f.properties.sigla}`}
                    transform={`translate(${b.cx.toFixed(1)} ${b.cy.toFixed(1)}) scale(${s.toFixed(
                      3,
                    )}) translate(${(-bx).toFixed(1)} ${(-by).toFixed(1)})`}
                  >
                    <BubbleField cluster={cl} {...handlers} />
                  </g>
                );
              })}
          </g>
        </svg>

        {/* Clusters ocultos: cartões HTML agregados por estado (crisp, legíveis em qualquer zoom).
            Ordenados por gasto crescente p/ que os maiores fiquem por cima ao se sobreporem. */}
        {!showClusters &&
          [...labelPos]
            .sort((a, b) => (byUf.get(a.sigla)?.total ?? 0) - (byUf.get(b.sigla)?.total ?? 0))
            .map((lp) => {
              const cl = byUf.get(lp.sigla);
              if (!cl) return null;
              const rows = stateAggregate(cl, mode, office.plural);
              return (
                <div
                  key={lp.sigla}
                  className={mode === "orientation" ? "agg-card-html wide" : "agg-card-html"}
                  style={{ left: lp.x, top: lp.y }}
                >
                <div className="agg-card-head">
                  <span className="agg-card-uf">{lp.sigla}</span>
                  <span className="agg-card-count">{cl.count} dep.</span>
                </div>
                {rows.map((r) => (
                  <div className="agg-card-row" key={r.label}>
                    {r.color && <i className="agg-dot" style={{ background: r.color }} />}
                    <span className="agg-card-label">{r.label}</span>
                    {mode === "orientation" && <span className="agg-card-n">{r.count}</span>}
                    <b className="agg-card-val">{fmtCompactCurrency(r.total)}</b>
                  </div>
                ))}
              </div>
            );
          })}
      </div>
    </>
  );
}

/** Pódio visual (prata–ouro–bronze) dos três maiores gastões do recorte. */
function Podium({
  podium,
  onSelect,
  onHover,
  onLeave,
}: {
  podium: Podiumist[];
  onSelect: (d: Deputy) => void;
  onHover: (d: Deputy, cost: number, rank: number) => (e: React.MouseEvent) => void;
  onLeave: () => void;
}) {
  const order = [1, 0, 2].filter((i) => podium[i]); // prata, ouro, bronze
  if (!order.length) return null;
  const photoSize = [82, 66, 58];
  const standHeight = [70, 48, 32];
  return (
    <div className="podium" role="list" aria-label="Pódio dos maiores gastões">
      {order.map((rank) => {
        const p = podium[rank];
        const medal = MEDALS[rank];
        const stepStyle = { ["--photo" as string]: `${photoSize[rank]}px` } as CSSProperties;
        return (
          <button
            key={p.deputy.id}
            className="podium-step"
            role="listitem"
            style={stepStyle}
            onClick={() => onSelect(p.deputy)}
            onMouseEnter={onHover(p.deputy, p.cost, rank)}
            onMouseMove={onHover(p.deputy, p.cost, rank)}
            onMouseLeave={onLeave}
            title={`${p.deputy.name} — ${fmtCurrency(p.cost)}`}
          >
            <span className="podium-medal">{medal.emoji}</span>
            <Avatar
              id={p.deputy.id}
              src={p.deputy.photo_url}
              name={p.deputy.name}
              className="podium-photo"
            />
            <span className="podium-name">{p.deputy.name}</span>
            <span className="podium-value">{fmtCompactCurrency(p.cost)}</span>
            <span
              className="podium-stand"
              style={{
                height: standHeight[rank],
                background: `linear-gradient(180deg, ${medal.color}, ${medal.color}55)`,
              }}
            >
              {rank + 1}º
            </span>
          </button>
        );
      })}
    </div>
  );
}

/**
 * Clustered bubble chart: deputies grouped into clusters (by party / state /
 * orientation). Each bubble is a deputy whose area is proportional to estimated
 * annual public cost. Hovering a photo spotlights it (the rest fades to gray)
 * and shows a short insights callout; clicking opens the full deputy card. A
 * live podium highlights the three biggest spenders in the current filter.
 */
export function ClusterBubbleChart({
  deputies,
  onSelect,
  filtersSlot,
}: {
  deputies: Deputy[];
  onSelect: (d: Deputy) => void;
  filtersSlot?: React.ReactNode;
}) {
  const { resolved } = useTheme();
  const office = useOffice();
  const c = chartColors(resolved);
  const [view, setView] = useState<"carousel" | "map">("carousel");
  const [groupBy, setGroupBy] = useState<GroupBy>("party");
  const [active, setActive] = useState(0);
  const [expanded, setExpanded] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [hover, setHover] = useState<Hover | null>(null);
  const rootRef = useRef<HTMLDivElement>(null);
  const reducedMotion =
    typeof window !== "undefined" &&
    window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

  // Esc sai do modo maximizado.
  useEffect(() => {
    if (!expanded) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setExpanded(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [expanded]);

  const { podium, topRank } = useMemo(() => topSpenders(deputies), [deputies]);
  const clusters = useMemo(() => buildClusters(deputies, groupBy), [deputies, groupBy]);
  const mapClusters = useMemo(
    () => (view === "map" ? buildClusters(deputies, "state") : []),
    [deputies, view],
  );

  const enterHover =
    (deputy: Deputy, cost: number, rank: number | undefined) => (e: React.MouseEvent) => {
      const rect = rootRef.current?.getBoundingClientRect();
      setHover({
        deputy,
        cost,
        rank,
        x: e.clientX - (rect?.left ?? 0),
        y: e.clientY - (rect?.top ?? 0),
      });
    };

  // Posiciona o callout perto do cursor, virando p/ a esquerda/cima nas bordas.
  let calloutPos: CSSProperties | null = null;
  if (hover) {
    const w = rootRef.current?.clientWidth ?? 0;
    const h = rootRef.current?.clientHeight ?? 0;
    const left = hover.x + 18 + CALLOUT_W > w ? hover.x - CALLOUT_W - 18 : hover.x + 18;
    const top = Math.max(8, Math.min(hover.y + 16, h - 210));
    calloutPos = { left: Math.max(8, left), top };
  }

  // Mantém o slide ativo dentro do intervalo quando o recorte muda.
  useEffect(() => {
    setActive((a) => (a >= clusters.length ? 0 : a));
  }, [clusters.length]);

  const changeGroup = (id: GroupBy) => {
    setHover(null);
    setActive(0);
    setGroupBy(id);
  };

  const go = (delta: number) => {
    if (!clusters.length) return;
    setHover(null);
    setActive((a) => (a + delta + clusters.length) % clusters.length);
  };

  // Auto-play: avança a cada 6s; pausa no hover (callout aberto) e respeita reduced-motion.
  useEffect(() => {
    if (view !== "carousel" || !playing || reducedMotion || hover || clusters.length < 2) return;
    const id = window.setInterval(
      () => setActive((a) => (a + 1) % clusters.length),
      6000,
    );
    return () => window.clearInterval(id);
  }, [view, playing, reducedMotion, hover, clusters.length]);

  const jump = (i: number) => {
    setHover(null);
    setActive(i);
  };

  const onCarouselKey = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowLeft") {
      e.preventDefault();
      go(-1);
    } else if (e.key === "ArrowRight") {
      e.preventDefault();
      go(1);
    }
  };

  const safeActive = clusters.length ? Math.min(active, clusters.length - 1) : 0;
  const current = clusters[safeActive];
  const clearHover = () => setHover(null);
  const handlers: BubbleHandlers = {
    topRank,
    idPrefix: view === "map" ? "map" : groupBy,
    onSelect,
    onEnter: enterHover,
    onLeave: clearHover,
  };

  return (
    <div className={expanded ? "cluster-root expanded" : "cluster-root"} ref={rootRef}>
      {expanded && filtersSlot && <div className="expanded-filters">{filtersSlot}</div>}

      <Podium podium={podium} onSelect={onSelect} onHover={enterHover} onLeave={clearHover} />

      <div className="cluster-controls">
        <div className="seg" role="group" aria-label="Visão">
          <button
            className={view === "carousel" ? "active" : ""}
            onClick={() => {
              setHover(null);
              setView("carousel");
            }}
            aria-pressed={view === "carousel"}
          >
            🎠 Carrossel
          </button>
          <button
            className={view === "map" ? "active" : ""}
            onClick={() => {
              setHover(null);
              setView("map");
            }}
            aria-pressed={view === "map"}
          >
            🗺️ Mapa
          </button>
        </div>

        {view === "carousel" ? (
          <div className="seg" role="group" aria-label="Agrupar por">
            {GROUP_OPTIONS.map((opt) => (
              <button
                key={opt.id}
                className={groupBy === opt.id ? "active" : ""}
                onClick={() => changeGroup(opt.id)}
                aria-pressed={groupBy === opt.id}
              >
                {opt.label}
              </button>
            ))}
          </div>
        ) : (
          <span className="cluster-hint">arraste para mover · role/＋− para zoom · filtre um estado para focar</span>
        )}

        <button
          className="maximize-btn"
          onClick={() => {
            setHover(null);
            setExpanded((v) => !v);
          }}
          aria-pressed={expanded}
          title={expanded ? "Sair da tela cheia (Esc)" : "Maximizar"}
        >
          {expanded ? "✕ Fechar" : "⤢ Maximizar"}
        </button>
      </div>

      {view === "carousel" && groupBy === "spectrum" && (
        <p className="cluster-note">
          ⚠️ A classificação esquerda/centro/direita é editorial e aproximada — leitura visual, não
          um juízo oficial.
        </p>
      )}

      {view === "map" && <BrazilMap clusters={mapClusters} handlers={handlers} />}

      {view === "carousel" && current && (
        <div
          className="carousel"
          style={{ ["--cluster" as string]: current.color } as CSSProperties}
          onKeyDown={onCarouselKey}
          tabIndex={0}
          aria-roledescription="carrossel de clusters"
        >
          <div className="carousel-bar">
            <button
              className="carousel-arrow"
              onClick={() => go(-1)}
              aria-label="Cluster anterior"
              disabled={clusters.length < 2}
            >
              ‹
            </button>
            <div className="carousel-title">
              <span className="cluster-dot" style={{ background: current.color }} />
              <strong>{current.label}</strong>
              <span className="cluster-meta">
                {current.count} dep. · {fmtCompactCurrency(current.total)}
              </span>
            </div>
            <span className="carousel-index">
              {safeActive + 1}/{clusters.length}
            </span>
            {!reducedMotion && (
              <button
                className={playing ? "carousel-arrow play active" : "carousel-arrow play"}
                onClick={() => setPlaying((v) => !v)}
                aria-label={playing ? "Pausar apresentação" : "Reproduzir apresentação"}
                title={playing ? "Pausar" : "Reproduzir automaticamente"}
                disabled={clusters.length < 2}
              >
                {playing ? "⏸" : "▶"}
              </button>
            )}
            <button
              className="carousel-arrow"
              onClick={() => go(1)}
              aria-label="Próximo cluster"
              disabled={clusters.length < 2}
            >
              ›
            </button>
          </div>

          <div className="cluster-slide" onMouseLeave={() => setHover(null)}>
            <svg
              key={`${groupBy}-${current.key}`}
              className="cluster-svg"
              viewBox={`${current.box.minX - PAD} ${current.box.minY - PAD} ${
                current.box.width + PAD * 2
              } ${current.box.height + PAD * 2}`}
              role="img"
              aria-label={`${current.label}: ${current.count} deputados`}
            >
              <BubbleField cluster={current} {...handlers} />
            </svg>
            <aside className="cluster-stats" style={{ ["--cluster" as string]: current.color } as CSSProperties}>
              <div className="stat-big">
                <FitText className="stat-num">
                  <AnimatedNumber value={current.count} format={(n) => fmtNumber(Math.round(n))} />
                </FitText>
                <span className="stat-cap">{office.plural.toLowerCase()}</span>
              </div>
              <div className="stat-big">
                <FitText className="stat-num">
                  <AnimatedNumber value={current.total} format={fmtCompactCurrency} />
                </FitText>
                <span className="stat-cap">custo público anual estimado</span>
              </div>
            </aside>
          </div>

          <div className="carousel-chips" role="tablist" aria-label="Ir para o cluster">
            {clusters.map((cl, i) => (
              <button
                key={`${groupBy}-${cl.key}`}
                role="tab"
                aria-selected={i === safeActive}
                className={i === safeActive ? "chip-nav active" : "chip-nav"}
                style={{ ["--cluster" as string]: cl.color } as CSSProperties}
                onClick={() => jump(i)}
              >
                {cl.label}
                <span className="chip-nav-count">{cl.count}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {hover && calloutPos && (
        <div
          className="cluster-callout"
          style={{
            ...calloutPos,
            width: CALLOUT_W,
            background: c.tooltipBg,
            border: `1px solid ${c.tooltipBorder}`,
            color: c.text,
          }}
        >
          <div className="callout-name">
            {hover.rank != null && <span>{MEDALS[hover.rank].emoji} </span>}
            {hover.deputy.name}
          </div>
          <div className="callout-line">
            <span style={{ color: c.muted }}>Gasto CEAP no ano (parcial)</span>
            <b>{fmtCurrency(hover.deputy.compensation.ceap?.year_to_date_reimbursed)}</b>
          </div>
          <div className="callout-line">
            <span style={{ color: c.muted }}>Taxa de ausência</span>
            <b>{fmtPercent(hover.deputy.voting.absence_rate)}</b>
          </div>
          <div className="callout-line">
            <span style={{ color: c.muted }}>Custo público anual (estim.)</span>
            <b>{fmtCurrency(hover.cost)}</b>
          </div>
        </div>
      )}
    </div>
  );
}
