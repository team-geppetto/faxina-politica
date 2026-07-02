import { useTheme, type ThemeMode } from "../lib/theme";

const OPTIONS: { mode: ThemeMode; icon: string; label: string }[] = [
  { mode: "light", icon: "☀", label: "Tema claro" },
  { mode: "dark", icon: "☾", label: "Tema escuro" },
  { mode: "auto", icon: "◑", label: "Tema automático (segue o sistema)" },
];

export function ThemeToggle() {
  const { mode, setMode } = useTheme();
  return (
    <div className="theme-toggle" role="group" aria-label="Seletor de tema">
      {OPTIONS.map((option) => (
        <button
          key={option.mode}
          className={mode === option.mode ? "active" : ""}
          title={option.label}
          aria-label={option.label}
          aria-pressed={mode === option.mode}
          onClick={() => setMode(option.mode)}
        >
          {option.icon}
        </button>
      ))}
    </div>
  );
}
