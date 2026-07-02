import { useEffect, useMemo, useState } from "react";
import type { Candidate, ElectoralIndex, ElectoralPosition } from "../types";
import type { ElectoralSelection } from "../lib/url";
import {
  ELECTORAL_YEAR,
  POSITION_ICON,
  isApto,
  isElected,
  loadCandidates,
  loadElectoralIndex,
} from "../lib/electoral";
import { fmtNumber } from "../lib/format";
import { InfoNote } from "./InfoNote";
import { CandidateDetail } from "./CandidateDetail";

interface Props {
  selection: ElectoralSelection;
  onChange: (next: Partial<ElectoralSelection>) => void;
}

export function Electoral({ selection, onChange }: Props) {
  const [index, setIndex] = useState<ElectoralIndex | null>(null);
  const [missing, setMissing] = useState(false);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [loading, setLoading] = useState(false);
  const [query, setQuery] = useState("");

  useEffect(() => {
    loadElectoralIndex().then((data) => {
      if (data && data.status === "ok") setIndex(data);
      else setMissing(true);
    });
  }, []);

  const position: ElectoralPosition | null = useMemo(() => {
    if (!index) return null;
    return (
      index.positions.find((p) => p.slug === selection.pos) ?? index.positions[0] ?? null
    );
  }, [index, selection.pos]);

  // UF padrão = a do recorte atual, senão a primeira do cargo (BR para presidente).
  const uf = useMemo(() => {
    if (!position) return null;
    const ufs = position.states.map((s) => s.uf);
    if (selection.uf && ufs.includes(selection.uf)) return selection.uf;
    return ufs[0] ?? null;
  }, [position, selection.uf]);

  // Mantém a URL coerente quando caímos em defaults (cargo/UF não informados ou inválidos).
  useEffect(() => {
    if (!position) return;
    if (selection.pos !== position.slug || selection.uf !== uf) {
      onChange({ pos: position.slug, uf });
    }
  }, [position, uf, selection.pos, selection.uf, onChange]);

  useEffect(() => {
    if (!position || !uf) return;
    setLoading(true);
    loadCandidates(position.slug, uf)
      .then(setCandidates)
      .finally(() => setLoading(false));
  }, [position, uf]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return candidates;
    return candidates.filter((c) =>
      `${c.name ?? ""} ${c.ballot_name ?? ""} ${c.party ?? ""}`.toLowerCase().includes(q),
    );
  }, [candidates, query]);

  const inaptos = useMemo(() => filtered.filter((c) => !isApto(c)).length, [filtered]);

  const openCand = useMemo(
    () => candidates.find((c) => c.sq_candidate === selection.cand) ?? null,
    [candidates, selection.cand],
  );

  if (missing) {
    return (
      <div className="panel-grid">
        <section className="panel span-2">
          <h2>Camada eleitoral indisponível</h2>
          <p className="panel-sub">
            Os dados eleitorais ({ELECTORAL_YEAR}) ainda não foram gerados. Rode o ETL{" "}
            <code>extract-electoral --csv data/tse --year {ELECTORAL_YEAR}</code>.
          </p>
        </section>
      </div>
    );
  }

  if (!index || !position) {
    return <p className="panel-sub" style={{ padding: "1rem" }}>Carregando candidatos…</p>;
  }

  const stateCount = position.states.find((s) => s.uf === uf);

  return (
    <div className="electoral panel-grid">
      <section className="panel span-2">
        <h2>🗳️ Camada eleitoral — eleição de {ELECTORAL_YEAR}</h2>
        <InfoNote>
          Todos os <strong>candidatos titulares</strong> (exclui vice/suplente) da eleição de{" "}
          {ELECTORAL_YEAR}, por cargo e UF, direto da base oficial <strong>consulta_cand</strong> do
          TSE. O selo <strong>APTO/INAPTO</strong> é a situação da candidatura no TSE — um{" "}
          <strong>fato</strong>, exibido sem rótulo de mérito e <strong>fora do score</strong>.
          Candidaturas de 2026 só saem após o registro (agosto/2026); até lá, {ELECTORAL_YEAR} é a
          eleição de referência.
        </InfoNote>

        <div className="electoral-positions">
          {index.positions.map((p) => (
            <button
              key={p.slug}
              type="button"
              className={p.slug === position.slug ? "active" : ""}
              onClick={() => onChange({ pos: p.slug, uf: null, cand: null })}
            >
              {POSITION_ICON[p.slug] ?? "•"} {p.label}
              <span className="electoral-count">{fmtNumber(p.total)}</span>
            </button>
          ))}
        </div>

        <div className="electoral-controls">
          <label>
            UF
            <select
              value={uf ?? ""}
              onChange={(e) => onChange({ uf: e.target.value, cand: null })}
            >
              {position.states.map((s) => (
                <option key={s.uf} value={s.uf}>
                  {s.uf} — {fmtNumber(s.total)} cand. ({fmtNumber(s.inapto)} inaptos)
                </option>
              ))}
            </select>
          </label>
          <input
            type="search"
            placeholder="Buscar candidato por nome ou partido…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <span className="electoral-summary">
            <strong>{fmtNumber(filtered.length)}</strong> candidatos ·{" "}
            <strong className="badge-inapto-text">{fmtNumber(inaptos)}</strong> inaptos
            {stateCount ? <> · {fmtNumber(stateCount.elected ?? 0)} eleitos</> : null}
          </span>
        </div>
      </section>

      <section className="panel span-2">
        {loading ? (
          <p className="panel-sub">Carregando candidatos…</p>
        ) : (
          <ul className="electoral-list">
            {filtered.map((c) => (
              <li key={c.sq_candidate ?? c.name}>
                <button
                  type="button"
                  className="electoral-row"
                  onClick={() => onChange({ cand: c.sq_candidate })}
                >
                  <span className="electoral-name">
                    {c.ballot_name || c.name}
                    {isElected(c) && <span className="electoral-elected" title="Eleito"> 🏆</span>}
                  </span>
                  <span className="electoral-party">{c.party}</span>
                  <span className={isApto(c) ? "badge-apto" : "badge-inapto"}>
                    {isApto(c) ? "APTO" : "INAPTO"}
                  </span>
                </button>
              </li>
            ))}
            {filtered.length === 0 && <li className="panel-sub">Nenhum candidato encontrado.</li>}
          </ul>
        )}
      </section>

      {openCand && (
        <CandidateDetail
          candidate={openCand}
          positionLabel={position.label}
          year={ELECTORAL_YEAR}
          onClose={() => onChange({ cand: null })}
        />
      )}
    </div>
  );
}
