import type { PresidentData } from "../types";

let cache: PresidentData | null | undefined;

/** Carrega o perfil factual do Presidente (data/president.json) — uma vez por sessão. */
export async function loadPresident(): Promise<PresidentData | null> {
  if (cache !== undefined) return cache;
  try {
    const response = await fetch("data/president.json", { cache: "no-cache" });
    if (!response.ok) {
      cache = null;
      return null;
    }
    cache = (await response.json()) as PresidentData;
    return cache;
  } catch {
    cache = null;
    return null;
  }
}
