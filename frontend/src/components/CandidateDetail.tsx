import { useEffect } from "react";
import type { Candidate } from "../types";
import { isApto, isElected } from "../lib/electoral";

interface Props {
  candidate: Candidate;
  positionLabel: string;
  year: number;
  onClose: () => void;
}

export function CandidateDetail({ candidate, positionLabel, year, onClose }: Props) {
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => event.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [onClose]);

  const apto = isApto(candidate);

  return (
    <div className="overlay" onClick={onClose}>
      <div className="modal modal-narrow" onClick={(event) => event.stopPropagation()}>
        <div className="modal-head">
          <div>
            <h2>{candidate.ballot_name || candidate.name}</h2>
            <div className="muted">
              {candidate.party} · {candidate.state} · {positionLabel} {year}
            </div>
          </div>
          <div className="modal-actions">
            <button className="close" onClick={onClose} aria-label="Fechar">
              ✕
            </button>
          </div>
        </div>

        <div className="modal-body modal-body-1col">
          <div className="detail-section">
            <h3>Elegibilidade no TSE</h3>
            <p>
              <span className={apto ? "badge-apto" : "badge-inapto"}>
                {apto ? "APTO" : "INAPTO"}
              </span>{" "}
              <span className="muted">
                — situação da candidatura (consulta_cand). É um <strong>fato</strong>, exibido sem
                rótulo de mérito e <strong>fora do score</strong>.
              </span>
            </p>
          </div>

          <div className="detail-section">
            <h3>Resultado do pleito</h3>
            <p>
              {candidate.election_result || "—"}
              {isElected(candidate) && " 🏆"}
            </p>
          </div>

          <div className="detail-section">
            <h3>Nome civil</h3>
            <p>{candidate.name}</p>
          </div>

          <p className="panel-sub">
            Fonte: TSE Dados Abertos — base oficial <strong>consulta_cand</strong> da eleição de{" "}
            {year}. Camada informativa; não compõe o score de integridade dos deputados em exercício.
          </p>
        </div>
      </div>
    </div>
  );
}
