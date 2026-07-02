import { useEffect, useMemo, useState } from "react";
import type { Database, Deputy } from "./types";
import {
  type Filters as FiltersState,
  OFFICES,
  type Office,
  applyFilters,
  loadDatabase,
  uniqueSorted,
} from "./lib/data";
import { OfficeContext } from "./lib/office";
import { type Tab, buildHash, parseHash } from "./lib/url";
import { Header } from "./components/Header";
import { Footer } from "./components/Footer";
import { InfoNote } from "./components/InfoNote";
import { LoadingSkeleton } from "./components/LoadingSkeleton";
import { Methodology } from "./components/Methodology";
import { Rankings } from "./components/Rankings";
import { Compare } from "./components/Compare";
import { Storytelling } from "./components/Storytelling";
import { Electoral } from "./components/Electoral";
import { President } from "./components/President";
import {
  INSIGHTS_HIDDEN_KEY,
  type InsightsData,
  InsightsModal,
  loadInsights,
} from "./components/InsightsModal";
import { SummaryBar } from "./components/SummaryBar";
import { Filters } from "./components/Filters";
import { DeputyGrid } from "./components/DeputyGrid";
import { DeputyDetail } from "./components/DeputyDetail";
import { ScoreDistribution } from "./components/charts/ScoreDistribution";
import { PartyScoreChart } from "./components/charts/PartyScoreChart";
import { PartySpendingChart } from "./components/charts/PartySpendingChart";
import { BubbleChart } from "./components/charts/BubbleChart";
import { ClusterBubbleChart } from "./components/charts/ClusterBubbleChart";
import { SpectrumChart } from "./components/charts/SpectrumChart";

const TABS: { id: Tab; label: string }[] = [
  { id: "panel", label: "Painel" },
  { id: "deputies", label: "Deputados" },
  { id: "parties", label: "Partidos" },
  { id: "rankings", label: "Rankings" },
  { id: "compare", label: "Comparar" },
  { id: "story", label: "História" },
  { id: "electoral", label: "Eleição 2022" },
  { id: "method", label: "Metodologia" },
];

export default function App() {
  const [urlInit] = useState(parseHash);
  const [office, setOffice] = useState<Office>(urlInit.office);
  const [db, setDb] = useState<Database | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState<FiltersState>(urlInit.filters);
  const [tab, setTab] = useState<Tab>(urlInit.tab);
  const [selected, setSelected] = useState<Deputy | null>(null);
  const [compareIds, setCompareIds] = useState<number[]>(urlInit.compareIds);
  const [electoral, setElectoral] = useState(urlInit.electoral);
  const [insights, setInsights] = useState<InsightsData | null>(null);
  const [showInsights, setShowInsights] = useState(false);

  useEffect(() => {
    let active = true;
    setDb(null);
    setError(null);
    setSelected(null);
    loadDatabase(office)
      .then((data) => active && setDb(data))
      .catch((err: Error) => active && setError(err.message));
    return () => {
      active = false;
    };
  }, [office]);

  // Carrega os insights do cargo atual e abre o pop-up na 1ª carga (salvo "não mostrar novamente").
  useEffect(() => {
    let active = true;
    loadInsights(OFFICES[office].insights).then((data) => {
      if (!active) return;
      setInsights(data);
      if (!data) return;
      let hidden = false;
      try {
        hidden = localStorage.getItem(INSIGHTS_HIDDEN_KEY) === "1";
      } catch {
        /* ignore */
      }
      if (!hidden && !urlInit.depId && office === urlInit.office) setShowInsights(true);
    });
    return () => {
      active = false;
    };
  }, [office, urlInit.depId, urlInit.office]);

  // Abre o deputado do deep-link (#/deputado/:id) assim que a base carrega.
  useEffect(() => {
    if (db && urlInit.depId != null) {
      setSelected(db.deputies.find((d) => d.id === urlInit.depId) ?? null);
    }
  }, [db, urlInit.depId]);

  // Reflete filtros/aba/deputado na URL (replaceState — link compartilhável, sem poluir o histórico).
  useEffect(() => {
    const hash = buildHash({
      filters,
      tab,
      depId: selected?.id ?? null,
      compareIds,
      electoral,
      office,
    });
    if (hash !== window.location.hash) {
      window.history.replaceState(null, "", hash);
    }
  }, [filters, tab, selected, compareIds, electoral, office]);

  // Navegação externa (colar link, editar hash, voltar/avançar) re-hidrata o estado.
  useEffect(() => {
    const onHash = () => {
      const s = parseHash();
      setFilters(s.filters);
      setTab(s.tab);
      setSelected(s.depId != null ? (db?.deputies.find((d) => d.id === s.depId) ?? null) : null);
      setCompareIds(s.compareIds);
      setElectoral(s.electoral);
      setOffice(s.office);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, [db]);

  const parties = useMemo(
    () => (db ? uniqueSorted(db.deputies.map((d) => d.party)) : []),
    [db],
  );
  const states = useMemo(
    () => (db ? uniqueSorted(db.deputies.map((d) => d.state)) : []),
    [db],
  );
  const filtered = useMemo(
    () => (db ? applyFilters(db.deputies, filters) : []),
    [db, filters],
  );

  if (error) {
    return (
      <div className="center-state">
        <h2>Não foi possível carregar os dados</h2>
        <p className="muted" style={{ maxWidth: 420 }}>{error}</p>
      </div>
    );
  }

  if (!db) {
    return <LoadingSkeleton />;
  }

  const update = (next: Partial<FiltersState>) => setFilters((prev) => ({ ...prev, ...next }));
  const meta = OFFICES[office];
  const sing = meta.singular.toLowerCase();
  const plur = meta.plural.toLowerCase();

  const filtersEl = (
    <Filters
      filters={filters}
      parties={parties}
      states={states}
      deputies={db.deputies}
      onPick={setSelected}
      resultCount={filtered.length}
      totalCount={db.deputies.length}
      onChange={update}
    />
  );

  return (
    <OfficeContext.Provider value={meta}>
    <div className="app">
      <Header
        db={db}
        office={office}
        onOfficeChange={(next) => {
          setOffice(next);
          if (tab === "president") setTab("panel");
        }}
        presidentActive={tab === "president"}
        onSelectPresident={() => setTab("president")}
        simplified={tab === "president"}
      />
      {tab !== "president" && <SummaryBar deputies={filtered} />}

      <div className="tabs-row">
        <div className="tabs">
          {TABS.map((item) => (
            <button
              key={item.id}
              className={tab === item.id ? "active" : ""}
              onClick={() => setTab(item.id)}
            >
              {item.id === "deputies" ? meta.plural : item.label}
            </button>
          ))}
        </div>
        {insights && (
          <button className="insights-open" onClick={() => setShowInsights(true)}>
            💡 Destaques
          </button>
        )}
      </div>

      {tab !== "method" &&
        tab !== "rankings" &&
        tab !== "compare" &&
        tab !== "story" &&
        tab !== "electoral" &&
        tab !== "president" &&
        filtersEl}

      {tab === "panel" && (
        <div className="panel-grid">
          <section className="panel span-2">
            <h2>Clusters de gasto — quem mais consome dinheiro público</h2>
            <InfoNote>
              O pódio 🥇🥈🥉 mostra os três maiores gastões do recorte atual (muda com os filtros).
              Cada bolha é um {sing} e o tamanho é o custo público anual estimado. Alterne entre 🎠{" "}
              <strong>Carrossel</strong> (navegue pelos clusters com as setas, teclas ← → ou os
              atalhos; agrupe por partido, estado ou orientação) e 🗺️ <strong>Mapa</strong> (clusters
              por estado sobre a silhueta real do Brasil, cor da UF = gasto total). Use{" "}
              <strong>⤢ Maximizar</strong> para tela cheia. Passe o mouse sobre uma foto para
              destacá-la; clique para abrir o card completo. Respeita os filtros acima.
            </InfoNote>
            <ClusterBubbleChart deputies={filtered} onSelect={setSelected} filtersSlot={filtersEl} />
          </section>
          <section className="panel span-2">
            <h2>Dispersão — integridade × gasto × custo</h2>
            <InfoNote>
              Cada bolha é um {sing}: eixo X = gasto {meta.quota} vs. a média da casa, eixo Y =
              integridade, tamanho = custo público anual estimado, cor = orientação. As faixas de
              fundo são verde/amarelo/vermelho do score. Use os filtros (inclusive orientação) acima.
            </InfoNote>
            <BubbleChart deputies={filtered} />
          </section>
          <section className="panel">
            <h2>Distribuição do score</h2>
            <p className="panel-sub">Quantidade de {plur} por faixa de integridade.</p>
            <ScoreDistribution deputies={filtered} />
          </section>
          <section className="panel">
            <h2>Score médio por partido</h2>
            <p className="panel-sub">Bancadas com 5+ {plur} no recorte atual.</p>
            <PartyScoreChart deputies={filtered} />
          </section>
        </div>
      )}

      {tab === "parties" && (
        <div className="panel-grid">
          <section className="panel">
            <h2>Integridade média por partido</h2>
            <p className="panel-sub">Ordenado do mais íntegro ao mais penalizado.</p>
            <PartyScoreChart deputies={filtered} />
          </section>
          <section className="panel">
            <h2>Gasto {meta.quota} médio por partido</h2>
            <p className="panel-sub">Média por {sing}, em milhares de reais.</p>
            <PartySpendingChart deputies={filtered} />
          </section>
          <section className="panel span-2">
            <h2>Integridade média por orientação</h2>
            <p className="panel-sub">
              Classificação ideológica aproximada (editorial) — esquerda/centro/direita. Partidos
              não mapeados ficam como "Indefinido".
            </p>
            <SpectrumChart deputies={filtered} />
          </section>
        </div>
      )}

      {tab === "deputies" && <DeputyGrid deputies={filtered} onSelect={setSelected} />}

      {tab === "rankings" && <Rankings db={db} onSelect={setSelected} />}

      {tab === "compare" && (
        <Compare db={db} selectedIds={compareIds} onChange={setCompareIds} onOpen={setSelected} />
      )}

      {tab === "story" && (
        <Storytelling db={db} insights={insights} onOpenDeputy={setSelected} onGoTab={setTab} />
      )}

      {tab === "electoral" && (
        <Electoral
          selection={electoral}
          onChange={(next) => setElectoral((prev) => ({ ...prev, ...next }))}
        />
      )}

      {tab === "president" && <President />}

      {tab === "method" && <Methodology db={db} />}

      <Footer />

      {selected && (
        <DeputyDetail
          deputy={selected}
          emendasYear={db.emendas_year}
          onClose={() => setSelected(null)}
        />
      )}

      {showInsights && insights && (
        <InsightsModal data={insights} onClose={() => setShowInsights(false)} />
      )}
    </div>
    </OfficeContext.Provider>
  );
}
