/** Esqueleto de carregamento (shimmer) no lugar do spinner — sensação de app mais fluido. */
export function LoadingSkeleton() {
  return (
    <div className="app" aria-busy="true" aria-label="Carregando">
      <div className="sk-header">
        <div className="sk sk-line" style={{ width: 140, height: 14 }} />
        <div className="sk sk-line" style={{ width: "min(420px, 70%)", height: 34, marginTop: 16 }} />
        <div className="sk sk-line" style={{ width: "min(560px, 90%)", height: 14, marginTop: 12 }} />
      </div>

      <div className="summary">
        {Array.from({ length: 5 }).map((_, i) => (
          <div className="kpi sk-kpi" key={i}>
            <div className="sk sk-line" style={{ width: "60%", height: 10 }} />
            <div className="sk sk-line" style={{ width: "45%", height: 24, marginTop: 12 }} />
          </div>
        ))}
      </div>

      <div className="deputy-grid" style={{ marginTop: 8 }}>
        {Array.from({ length: 8 }).map((_, i) => (
          <div className="card sk-card" key={i}>
            <div className="card-head">
              <div className="sk sk-avatar" />
              <div style={{ flex: 1 }}>
                <div className="sk sk-line" style={{ width: "70%", height: 14 }} />
                <div className="sk sk-line" style={{ width: "40%", height: 10, marginTop: 8 }} />
              </div>
            </div>
            <div className="sk sk-line" style={{ width: "100%", height: 8, marginTop: 6 }} />
            <div className="sk sk-line" style={{ width: "100%", height: 8 }} />
            <div className="sk sk-line" style={{ width: "100%", height: 8 }} />
          </div>
        ))}
      </div>
    </div>
  );
}
