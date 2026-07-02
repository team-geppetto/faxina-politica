from __future__ import annotations

from poligrafo_politico.frentes import build_payload


def _front(fid: int, titulo: str) -> dict:
    return {"id": fid, "titulo": titulo, "idLegislatura": 57}


def test_build_payload_builds_catalog_and_dedups_ids() -> None:
    payload = build_payload(
        {
            100: [_front(1, "Agropecuária"), _front(2, "Saúde"), _front(1, "Agropecuária")],
            200: [],
        }
    )

    catalog = payload["catalog"]
    assert catalog == {"1": "Agropecuária", "2": "Saúde"}

    by_id = {r["deputy_id"]: r for r in payload["records"]}
    assert by_id[100]["frentes_count"] == 2  # id 1 deduplicado
    assert by_id[100]["frentes"] == [1, 2]  # ordenado
    assert by_id[200]["frentes_count"] == 0
    assert by_id[200]["frentes"] == []
    assert payload["count"] == 2


def test_build_payload_skips_fronts_without_id() -> None:
    payload = build_payload({1: [{"titulo": "Sem id"}, _front(5, "Educação")]})
    assert payload["records"][0]["frentes"] == [5]
    assert payload["catalog"] == {"5": "Educação"}
