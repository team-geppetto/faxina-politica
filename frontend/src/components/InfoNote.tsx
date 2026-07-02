import type { ReactNode } from "react";

/**
 * Descrição colapsável de um painel (nativo `<details>`, sem JS). Mantém a
 * primeira dobra enxuta — o texto explicativo fica atrás de um "ⓘ".
 */
export function InfoNote({ children, label = "Como ler" }: { children: ReactNode; label?: string }) {
  return (
    <details className="info-note">
      <summary>
        <span className="info-note-icon" aria-hidden>
          ⓘ
        </span>
        {label}
      </summary>
      <div className="info-note-body">{children}</div>
    </details>
  );
}
