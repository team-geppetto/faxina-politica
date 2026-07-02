import { useEffect, useState } from "react";

interface Props {
  /** Deputy id, used to try a locally-served photo first (`photos/<id>.jpg`). */
  id?: number | null;
  src: string | null;
  name: string;
  className?: string;
}

const PLACEHOLDER =
  "data:image/svg+xml," +
  encodeURIComponent(
    `<svg xmlns='http://www.w3.org/2000/svg' width='80' height='80'>
       <rect width='80' height='80' fill='#1b2236'/>
       <text x='50%' y='54%' fill='#5f6b85' font-size='30' font-family='sans-serif'
         text-anchor='middle' dominant-baseline='middle'>👤</text>
     </svg>`,
  );

export function Avatar({ id, src, name, className = "avatar" }: Props) {
  // Preference order: local photo (no cross-origin, no hotlink block) → remote
  // Câmara URL → inline placeholder.
  const sources = [
    id != null ? `photos/${id}.jpg` : null,
    src,
  ].filter((value): value is string => Boolean(value));

  const [index, setIndex] = useState(0);
  useEffect(() => setIndex(0), [id, src]);

  const current = index < sources.length ? sources[index] : PLACEHOLDER;

  return (
    <img
      className={className}
      src={current}
      alt={`Foto de ${name}`}
      loading="lazy"
      decoding="async"
      // The Câmara photo host blocks cross-origin hotlinking via the Referer
      // header; sending no referrer lets the remote fallback load when used.
      referrerPolicy="no-referrer"
      onError={() => setIndex((value) => value + 1)}
    />
  );
}
