import type { Deputy } from "../types";
import { BAND_COLORS, BAND_LABELS, scoreBand } from "./colors";
import { fmtCompactCurrency, fmtNumber, fmtPercent } from "./format";

// Card de compartilhamento gerado 100% no cliente (offline, sem dependência nova):
// montamos um SVG e o rasterizamos via canvas → PNG. A foto é embutida como **data URL**
// para o canvas não ser "tingido" (cross-origin) e o toBlob funcionar.

const W = 640;
const H = 380;

function esc(text: string): string {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function truncate(text: string, max: number): string {
  return text.length > max ? `${text.slice(0, max - 1)}…` : text;
}

function initials(name: string): string {
  const parts = name.trim().split(/\s+/);
  return ((parts[0]?.[0] ?? "") + (parts.length > 1 ? (parts[parts.length - 1]?.[0] ?? "") : ""))
    .toUpperCase();
}

function slug(name: string): string {
  return name
    .normalize("NFKD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[^A-Za-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .toLowerCase();
}

async function toDataUrl(url: string): Promise<string | null> {
  try {
    const response = await fetch(url);
    if (!response.ok) return null;
    const blob = await response.blob();
    return await new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = () => resolve(typeof reader.result === "string" ? reader.result : null);
      reader.onerror = () => resolve(null);
      reader.readAsDataURL(blob);
    });
  } catch {
    return null;
  }
}

function buildSvg(deputy: Deputy, photoDataUrl: string | null): string {
  const score = Math.max(0, Math.min(1000, deputy.score.integrity));
  const band = scoreBand(deputy.score.integrity);
  const color = BAND_COLORS[band];
  const year = deputy.fiscal.year ?? deputy.compensation?.year ?? new Date().getFullYear();
  const markerX = 200 + (380 * score) / 1000;

  const photo = photoDataUrl
    ? `<image href="${photoDataUrl}" x="40" y="90" width="140" height="140" clip-path="url(#clip)" preserveAspectRatio="xMidYMid slice"/>`
    : `<circle cx="110" cy="160" r="70" fill="#1b2236"/>` +
      `<text x="110" y="160" fill="#5f6b85" font-size="44" font-family="sans-serif" text-anchor="middle" dominant-baseline="central">${esc(initials(deputy.name))}</text>`;

  const stats: [string, string][] = [
    [
      "Custo público/ano (estim.)",
      fmtCompactCurrency(
        Number(deputy.compensation?.estimated_public_cost?.annual_max_with_office_and_housing ?? 0),
      ),
    ],
    ["Ausência em votações", fmtPercent(deputy.voting.absence_rate)],
    ["Proposições viraram lei", fmtNumber(deputy.legislative?.became_law ?? 0)],
  ];
  const statsEl = stats
    .map(([label, value], index) => {
      const y = 280 + index * 24;
      return (
        `<text x="200" y="${y}" font-size="15" fill="#9aa6bd" font-family="sans-serif">${esc(label)}</text>` +
        `<text x="600" y="${y}" font-size="16" fill="#e8ecf4" font-weight="700" text-anchor="end" font-family="sans-serif">${esc(value)}</text>`
      );
    })
    .join("");

  return (
    `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">` +
    `<defs>` +
    `<clipPath id="clip"><circle cx="110" cy="160" r="70"/></clipPath>` +
    `<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="#dc2626"/><stop offset="0.5" stop-color="#d97706"/><stop offset="1" stop-color="#16a34a"/></linearGradient>` +
    `<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#131a2e"/></linearGradient>` +
    `</defs>` +
    `<rect width="${W}" height="${H}" rx="22" fill="url(#bg)"/>` +
    `<rect width="6" height="${H}" fill="${color}"/>` +
    photo +
    `<text x="200" y="120" font-size="30" font-weight="800" fill="#f3f6fc" font-family="'Space Grotesk',sans-serif">${esc(truncate(deputy.name, 24))}</text>` +
    `<text x="200" y="150" font-size="18" fill="#9aa6bd" font-family="sans-serif">${esc(`${deputy.party} · ${deputy.state}`)}</text>` +
    `<text x="200" y="222" font-family="'Space Grotesk',sans-serif"><tspan font-size="64" font-weight="800" fill="${color}">${score}</tspan><tspan font-size="22" fill="#9aa6bd"> /1000</tspan></text>` +
    `<text x="${markerX.toFixed(0)}" y="200" font-size="16" font-weight="700" fill="${color}" text-anchor="middle" font-family="sans-serif">${esc(BAND_LABELS[band])}</text>` +
    `<rect x="200" y="240" width="380" height="12" rx="6" fill="#222a3f"/>` +
    `<rect x="200" y="240" width="380" height="12" rx="6" fill="url(#bar)" opacity="0.85"/>` +
    `<circle cx="${markerX.toFixed(1)}" cy="246" r="9" fill="#ffffff" stroke="${color}" stroke-width="3"/>` +
    statsEl +
    `<text x="${W / 2}" y="362" font-size="13" fill="#7b87a0" text-anchor="middle" font-family="sans-serif">Score dos Políticos · Dados ${year} (parcial) · Team-Geppetto</text>` +
    `</svg>`
  );
}

/** Gera e baixa um PNG do card do deputado. Lança em caso de falha (para o chamador avisar). */
export async function exportDeputyImage(deputy: Deputy): Promise<void> {
  const photo = await toDataUrl(`photos/${deputy.id}.jpg`);
  const svg = buildSvg(deputy, photo);
  const svgUrl = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml;charset=utf-8" }));

  try {
    const image = new Image();
    image.decoding = "async";
    await new Promise<void>((resolve, reject) => {
      image.onload = () => resolve();
      image.onerror = () => reject(new Error("Falha ao renderizar o SVG"));
      image.src = svgUrl;
    });

    const scale = 2; // exporta em 2× (telas retina / redes sociais)
    const canvas = document.createElement("canvas");
    canvas.width = W * scale;
    canvas.height = H * scale;
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("Canvas indisponível");
    ctx.scale(scale, scale);
    ctx.drawImage(image, 0, 0);

    const pngBlob = await new Promise<Blob>((resolve, reject) =>
      canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error("toBlob falhou"))), "image/png"),
    );

    const link = document.createElement("a");
    link.href = URL.createObjectURL(pngBlob);
    link.download = `score-${slug(deputy.name)}.png`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(link.href);
  } finally {
    URL.revokeObjectURL(svgUrl);
  }
}
