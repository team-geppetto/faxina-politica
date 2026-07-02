"""Sinal factual de "interesse próprio" do Legislativo (FEAT-23).

Rubrica **pública, versionada e auditável**: identifica proposições que tratam de
**remuneração/privilégio do próprio Legislativo** (subsídio, verbas, imunidade, foro, cota…),
casando termos sobre a `ementa` + `keywords` da proposição.

É um sinal **informativo e conservador** — exibido como fato no card, **fora do score** (não fazemos
juízo de valor). Para reduzir falsos positivos, exige a co-ocorrência de um termo de **privilégio**
com um termo **parlamentar** (ex.: "subsídio" só conta se o texto também mencionar deputado/
parlamentar; "subsídio agrícola" sozinho não conta). Termos já específicos do Legislativo
("decoro parlamentar", "imunidade parlamentar", "cota parlamentar") satisfazem ambas as condições.
"""

from __future__ import annotations

import unicodedata

# Termos de privilégio/remuneração (normalizados: minúsculos, sem acento).
PRIVILEGE_TERMS: tuple[str, ...] = (
    "subsidio",
    "verba de gabinete",
    "verba indenizatoria",
    "auxilio-moradia",
    "auxilio moradia",
    "cota parlamentar",
    "cota para o exercicio",
    "ajuda de custo",
    "imunidade parlamentar",
    "decoro parlamentar",
    "foro privilegiado",
    "prerrogativa de foro",
)

# Termos que ancoram o texto no próprio Legislativo (evita falsos positivos).
PARLIAMENTARY_TERMS: tuple[str, ...] = (
    "deputad",
    "parlamentar",
    "congressista",
    "senador",
    "camara dos deputados",
)


def normalize(text: str | None) -> str:
    decomposed = unicodedata.normalize("NFKD", str(text or ""))
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return without_accents.lower()


def matches_self_interest(text: str | None) -> bool:
    """True quando o texto trata de remuneração/privilégio do próprio Legislativo."""
    norm = normalize(text)
    if not norm:
        return False
    has_privilege = any(term in norm for term in PRIVILEGE_TERMS)
    has_parliamentary = any(term in norm for term in PARLIAMENTARY_TERMS)
    return has_privilege and has_parliamentary
