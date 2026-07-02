import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

export type ThemeMode = "light" | "dark" | "auto";
type Resolved = "light" | "dark";

export const THEME_STORAGE_KEY = "poligrafo-theme";

function systemPrefersDark(): boolean {
  return typeof window !== "undefined" && window.matchMedia
    ? window.matchMedia("(prefers-color-scheme: dark)").matches
    : false;
}

export function resolveTheme(mode: ThemeMode): Resolved {
  if (mode === "auto") return systemPrefersDark() ? "dark" : "light";
  return mode;
}

export function readStoredMode(): ThemeMode {
  try {
    const value = localStorage.getItem(THEME_STORAGE_KEY);
    if (value === "light" || value === "dark" || value === "auto") return value;
  } catch {
    /* ignore */
  }
  return "light"; // default: light, para clareza
}

function applyResolved(resolved: Resolved): void {
  document.documentElement.dataset.theme = resolved;
}

interface ThemeContextValue {
  mode: ThemeMode;
  resolved: Resolved;
  setMode: (mode: ThemeMode) => void;
}

const ThemeContext = createContext<ThemeContextValue | null>(null);

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [mode, setMode] = useState<ThemeMode>(readStoredMode);
  const [resolved, setResolved] = useState<Resolved>(() => resolveTheme(readStoredMode()));

  useEffect(() => {
    const next = resolveTheme(mode);
    setResolved(next);
    applyResolved(next);
    try {
      localStorage.setItem(THEME_STORAGE_KEY, mode);
    } catch {
      /* ignore */
    }

    if (mode !== "auto" || !window.matchMedia) return;
    const query = window.matchMedia("(prefers-color-scheme: dark)");
    const onChange = () => {
      const updated = query.matches ? "dark" : "light";
      setResolved(updated);
      applyResolved(updated);
    };
    query.addEventListener("change", onChange);
    return () => query.removeEventListener("change", onChange);
  }, [mode]);

  return (
    <ThemeContext.Provider value={{ mode, resolved, setMode }}>{children}</ThemeContext.Provider>
  );
}

export function useTheme(): ThemeContextValue {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error("useTheme deve ser usado dentro de <ThemeProvider>");
  return ctx;
}

export interface ChartColors {
  axis: string;
  grid: string;
  tooltipBg: string;
  tooltipBorder: string;
  text: string;
  muted: string;
  cursor: string;
}

/** Concrete colors for Recharts (SVG attributes can't read CSS variables). */
export function chartColors(resolved: Resolved): ChartColors {
  if (resolved === "dark") {
    return {
      axis: "#97a2b8",
      grid: "rgba(255,255,255,0.08)",
      tooltipBg: "#111728",
      tooltipBorder: "rgba(255,255,255,0.16)",
      text: "#e8ecf4",
      muted: "#97a2b8",
      cursor: "rgba(255,255,255,0.06)",
    };
  }
  return {
    axis: "#59647a",
    grid: "rgba(15,23,42,0.10)",
    tooltipBg: "#ffffff",
    tooltipBorder: "rgba(15,23,42,0.18)",
    text: "#0f172a",
    muted: "#59647a",
    cursor: "rgba(15,23,42,0.05)",
  };
}
