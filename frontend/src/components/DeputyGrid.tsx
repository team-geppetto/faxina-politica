import { useEffect, useState } from "react";
import type { Deputy } from "../types";
import { useOffice } from "../lib/office";
import { DeputyCard } from "./DeputyCard";

const PAGE = 36;

interface Props {
  deputies: Deputy[];
  onSelect: (deputy: Deputy) => void;
}

export function DeputyGrid({ deputies, onSelect }: Props) {
  const office = useOffice();
  const [limit, setLimit] = useState(PAGE);

  // Reset pagination whenever the filtered set changes size/order.
  useEffect(() => setLimit(PAGE), [deputies]);

  if (deputies.length === 0) {
    return <p className="muted" style={{ textAlign: "center", padding: "40px 0" }}>
      Nenhum {office.singular.toLowerCase()} corresponde aos filtros.
    </p>;
  }

  return (
    <>
      <div className="deputy-grid">
        {deputies.slice(0, limit).map((deputy) => (
          <DeputyCard key={deputy.id} deputy={deputy} onSelect={onSelect} />
        ))}
      </div>
      {limit < deputies.length && (
        <button className="load-more" onClick={() => setLimit((value) => value + PAGE)}>
          Mostrar mais ({deputies.length - limit} restantes)
        </button>
      )}
    </>
  );
}
