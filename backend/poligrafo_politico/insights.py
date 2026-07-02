"""Gera os cards de insights da landing (FEAT-03).

Produz `data/insights.json` — um arquivo **editável e versionado** que alimenta o
carrossel de destaques no frontend. Os **números são factuais** (derivados do
`database.json`); o **texto é editável** e pode, no futuro, ser escrito/refinado por IA
(mantendo a fronteira: número = dado, texto = editorial). O salário mínimo é um valor
**versionado e editável** (não hard-coded no frontend).
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean

from poligrafo_politico.io import read_json, write_json

# Salário mínimo mensal de referência (editável; confirmar valor oficial vigente).
DEFAULT_MINIMUM_WAGE_MONTHLY = 1518.00

# Cards EDITORIAIS de reflexão/indignação/motivação (baseados em insights.txt).
# São opinião/reflexão sobre o sistema de privilégios — apartidários e sem citar
# pessoas. Ficam claramente separados dos cards factuais; texto totalmente editável.
REFLECTION_CARDS = [
    {
        "id": "reflexao-saude",
        "kind": "quote",
        "label": "Saúde",
        "emphasis": "high",
        "metric": None,
        "title": "Se o SUS é bom para você, por que não para eles?",
        "body": (
            "Sua vida pode esperar meses por um exame. A deles tem prioridade e reembolso "
            "integral nos hospitais mais caros do país — pagos com o seu imposto."
        ),
        "source": None,
        "enabled": True,
        "weight": 3,
    },
    {
        "id": "reflexao-moradia",
        "kind": "quote",
        "label": "Moradia",
        "emphasis": "high",
        "metric": None,
        "title": "Você conta moedas pro aluguel. E o auxílio-moradia deles?",
        "body": (
            "Quem já está no topo da pirâmide salarial ainda recebe auxílio-moradia, "
            "auxílio-paletó, cota… Penduricalhos para quem menos precisa."
        ),
        "source": None,
        "enabled": True,
        "weight": 3,
    },
    {
        "id": "reflexao-salario-minimo",
        "kind": "quote",
        "label": "Desconexão",
        "emphasis": "normal",
        "metric": None,
        "title": "Quem decide o salário mínimo já viveu com ele?",
        "body": (
            "Quem cria as leis financeiras está a anos-luz da realidade de quem precisa "
            "obedecê-las e sobreviver com o mínimo."
        ),
        "source": None,
        "enabled": True,
        "weight": 2,
    },
    {
        "id": "reflexao-cota",
        "kind": "quote",
        "label": "Prestação de contas",
        "emphasis": "normal",
        "metric": None,
        "title": "Na sua empresa, cada centavo exige nota fiscal. E a cota?",
        "body": (
            "Você justifica cada gasto no trabalho. A cota parlamentar aprova jantares e "
            "aluguéis de carros de luxo — com dinheiro público."
        ),
        "source": None,
        "enabled": True,
        "weight": 2,
    },
    {
        "id": "reflexao-seguranca",
        "kind": "quote",
        "label": "Segurança",
        "emphasis": "normal",
        "metric": None,
        "title": "Decidem sobre segurança de dentro do carro blindado",
        "body": (
            "Eles não sentem o medo do ponto de ônibus ou da volta tarde do trabalho. "
            "A violência não chega ao condomínio de quem legisla sobre ela."
        ),
        "source": None,
        "enabled": True,
        "weight": 2,
    },
    {
        "id": "reflexao-foro",
        "kind": "quote",
        "label": "Justiça",
        "emphasis": "high",
        "metric": None,
        "title": "Pra você a justiça é rápida; pra eles, prescreve",
        "body": (
            "Um pequeno atraso de imposto e a cobrança é implacável. Foro privilegiado e "
            "recursos infinitos viram escudo contra a punição."
        ),
        "source": None,
        "enabled": True,
        "weight": 3,
    },
    {
        "id": "reflexao-emprego",
        "kind": "quote",
        "label": "Responsabilidade",
        "emphasis": "normal",
        "metric": None,
        "title": "Você é demitido por um erro. E quem falta às sessões?",
        "body": (
            "O trabalhador perde o emprego por justa causa. O parlamentar falta, vota contra "
            "o povo, se envolve em escândalo — e segue no cargo."
        ),
        "source": None,
        "enabled": True,
        "weight": 2,
    },
    {
        "id": "reflexao-skin-in-the-game",
        "kind": "reflection",
        "label": "Pele em risco",
        "emphasis": "normal",
        "metric": None,
        "title": "Quem faz as regras não sofre as consequências",
        "body": (
            "Más decisões custam emprego e dinheiro ao cidadão comum. A vida de quem corta a "
            "saúde ou a segurança pública segue intacta. Falta 'pele em risco'."
        ),
        "source": None,
        "enabled": True,
        "weight": 2,
    },
    {
        "id": "reflexao-representante-ou-chefe",
        "kind": "reflection",
        "label": "Pacto social",
        "emphasis": "high",
        "metric": None,
        "title": "Eles são seus representantes — ou seus chefes?",
        "body": (
            "Político é servidor público: contratado por você, por tempo determinado. "
            "Privilégios que afastam da vida comum invertem esse pacto."
        ),
        "source": None,
        "enabled": True,
        "weight": 3,
    },
    {
        "id": "reflexao-imposto",
        "kind": "reflection",
        "label": "Seu imposto",
        "emphasis": "normal",
        "metric": None,
        "title": "Imposto deveria ser investimento, não tributo a uma casta",
        "body": (
            "Quando o que você paga sustenta privilégios em vez de hospitais e escolas, o "
            "imposto vira confisco — e a confiança nas instituições desmorona."
        ),
        "source": None,
        "enabled": True,
        "weight": 2,
    },
    {
        "id": "motivacao-voto",
        "kind": "reflection",
        "label": "Faça o certo",
        "emphasis": "high",
        "metric": None,
        "title": "O sistema só muda quando o seu voto cobra a conta",
        "body": (
            "Ninguém abre mão de privilégio por bondade. Muda quando manter custa mais que "
            "perder. Seu voto consciente e sua fiscalização são esse custo. Escolha com dados."
        ),
        "source": None,
        "enabled": True,
        "weight": 4,
    },
    {
        "id": "motivacao-cansaco",
        "kind": "reflection",
        "label": "Não desista",
        "emphasis": "normal",
        "metric": None,
        "title": "A sua exaustão é a maior aliada do privilégio",
        "body": (
            "O sistema aposta no seu cansaço para aprovar na surdina o que a rua barrou. "
            "Fiscalização constante e voto informado quebram esse jogo."
        ),
        "source": None,
        "enabled": True,
        "weight": 3,
    },
]


def _fmt_brl(value: float) -> str:
    """Formata em estilo pt-BR: 1518.0 -> '1.518,00'."""
    return f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def _fmt_compact(value: float) -> str:
    """Valor compacto pt-BR: 2_760_000 -> 'R$ 2,8 mi'; 125000 -> 'R$ 125 mil'."""
    if value >= 1_000_000:
        return f"R$ {value / 1_000_000:.1f}".replace(".", ",") + " mi"
    if value >= 1_000:
        return f"R$ {round(value / 1_000)} mil"
    return f"R$ {_fmt_brl(value)}"


def _public_cost(deputy: dict) -> float:
    epc = (deputy.get("compensation") or {}).get("estimated_public_cost") or {}
    return float(epc.get("annual_max_with_office_and_housing") or 0)


def _representative_compensation(deputies: list[dict]) -> dict:
    """Verbas estatutárias (iguais para todos) — pega o 1º registro completo."""
    for deputy in deputies:
        comp = deputy.get("compensation") or {}
        if (comp.get("salary") or {}).get("monthly_gross"):
            return comp
    return {}


def build_payload(
    database: dict,
    minimum_wage_monthly: float = DEFAULT_MINIMUM_WAGE_MONTHLY,
    singular: str = "deputado",
    plural: str = "deputados",
    house: str = "Câmara",
) -> dict:
    deputies = database.get("deputies", [])
    count = len(deputies)
    annual_min_wage = minimum_wage_monthly * 12
    costs = [(_public_cost(d), d) for d in deputies if _public_cost(d) > 0]
    avg_cost = mean(c for c, _ in costs) if costs else 0.0
    top_cost, top_deputy = max(costs, key=lambda x: x[0]) if costs else (0.0, {})
    avg_in_wages = round(avg_cost / annual_min_wage) if annual_min_wage else 0
    top_in_wages = round(top_cost / annual_min_wage) if annual_min_wage else 0
    total_laws = sum((d.get("legislative") or {}).get("became_law", 0) or 0 for d in deputies)
    avg_score = round(mean(d["score"]["integrity"] for d in deputies)) if deputies else 0
    year = database.get("year")

    comp = _representative_compensation(deputies)
    salary_m = float((comp.get("salary") or {}).get("monthly_gross") or 0)
    office_m = float((comp.get("office_staff_budget") or {}).get("monthly_limit") or 0)
    housing_m = float((comp.get("housing_allowance") or {}).get("monthly_limit") or 0)
    mandate_total = float((comp.get("mandate_allowance") or {}).get("term_total_limit") or 0)
    ceap_months = [
        (d.get("compensation") or {}).get("ceap", {}).get("monthly_average_reimbursed")
        for d in deputies
    ]
    ceap_valid = [c for c in ceap_months if isinstance(c, (int, float))]
    ceap_avg_m = mean(ceap_valid) if ceap_valid else 0.0
    recess_total = float((database.get("summary") or {}).get("total_recess_expenses") or 0)

    def in_wages_month(value: float) -> float:
        return round(value / minimum_wage_monthly, 1) if minimum_wage_monthly else 0

    cards = [
        {
            "id": "salario-mensal",
            "kind": "stat",
            "label": "Salário (subsídio)",
            "emphasis": "high",
            "title": f"Quanto ganha um {singular}, por mês",
            "metric": f"R$ {_fmt_brl(salary_m)}",
            "body": (
                f"O subsídio mensal de um {singular} equivale a cerca de "
                f"{in_wages_month(salary_m)} salários mínimos — todo mês. E isso é só o começo: "
                "ainda há gabinete, moradia, cota e mais."
            ),
            "source": "Câmara — subsídio parlamentar (valor estatutário)",
            "enabled": True,
            "weight": 11,
        },
        {
            "id": "custo-vs-salario-minimo",
            "kind": "comparison",
            "label": "Custo ao contribuinte",
            "emphasis": "high",
            "title": f"Quanto custa um {singular} por ano",
            "metric": f"≈ {avg_in_wages} salários mínimos",
            "body": (
                "Somando tudo (subsídio, gabinete, auxílio-moradia e cota), o custo público "
                f"anual estimado de um {singular} equivale a cerca de {avg_in_wages} pessoas "
                f"recebendo um salário mínimo o ano inteiro. Você banca isso — {count} vezes."
            ),
            "source": "Câmara — projeção anual de custo público",
            "enabled": True,
            "weight": 10,
        },
        {
            "id": "verba-gabinete",
            "kind": "stat",
            "label": "Verba de gabinete",
            "emphasis": "normal",
            "title": "Verba para contratar assessores",
            "metric": f"até {_fmt_compact(office_m)} / mês",
            "body": (
                f"Cada {singular} pode gastar essa verba por mês para pagar a própria equipe de "
                "assessores. Não vai para o bolso dele — mas é dinheiro público, e muito."
            ),
            "source": "Câmara — cota para contratação de secretários parlamentares",
            "enabled": True,
            "weight": 8,
        },
        {
            "id": "auxilio-moradia",
            "kind": "stat",
            "label": "Auxílio-moradia",
            "emphasis": "normal",
            "title": "Ajuda para morar em Brasília",
            "metric": f"R$ {_fmt_brl(housing_m)} / mês",
            "body": (
                "Pago a quem não ocupa um dos apartamentos funcionais — para bancar a moradia "
                "na capital. Um benefício que o trabalhador comum não tem."
            ),
            "source": "Câmara — auxílio-moradia (limite mensal)",
            "enabled": True,
            "weight": 7,
        },
        {
            "id": "cota-parlamentar",
            "kind": "stat",
            "label": "Cota parlamentar (CEAP)",
            "emphasis": "normal",
            "title": "A cota para a atividade parlamentar",
            "metric": f"R$ {_fmt_brl(ceap_avg_m)} / mês",
            "body": (
                "Reembolso médio de despesas (passagens, combustível, divulgação, escritório...). "
                "É indenizatório, mas sai do seu bolso e nem sempre é bem usado."
            ),
            "source": "Câmara — CEAP (média mensal reembolsada)",
            "enabled": True,
            "weight": 6,
        },
        {
            "id": "ajuda-de-custo",
            "kind": "stat",
            "label": "Ajuda de custo",
            "emphasis": "normal",
            "title": "Bônus de início e fim de mandato",
            "metric": f"R$ {_fmt_brl(mandate_total)}",
            "body": (
                "Além do salário, há uma ajuda de custo no valor de um subsídio na posse e outra "
                "no fim do mandato. Dois 'salários extras' só por começar e terminar."
            ),
            "source": "Câmara — ajuda de custo (início/fim de mandato)",
            "enabled": True,
            "weight": 6,
        },
        {
            "id": "maior-gastao",
            "kind": "stat",
            "label": "Recorde de custo",
            "emphasis": "high",
            "title": "Quem mais custa ao contribuinte",
            "metric": top_deputy.get("name", "—"),
            "body": (
                f"{top_deputy.get('name', '—')} ({top_deputy.get('party', '—')}-"
                f"{top_deputy.get('state', '—')}) lidera o custo público estimado — cerca de "
                f"{top_in_wages} salários mínimos por ano em uma só pessoa."
            ),
            "source": "Ranking de custo público",
            "enabled": True,
            "weight": 9,
        },
        {
            "id": "recesso",
            "kind": "stat",
            "label": "No recesso",
            "emphasis": "normal",
            "title": "Gasto durante o recesso",
            "metric": _fmt_compact(recess_total),
            "body": (
                "Mesmo nas semanas de recesso parlamentar, a cota continua sendo usada. "
                "Este foi o total gasto pela Casa no período."
            ),
            "source": "Câmara — despesas em janelas de recesso",
            "enabled": True,
            "weight": 5,
        },
        {
            "id": "viraram-lei",
            "kind": "stat",
            "label": "Entrega",
            "emphasis": "normal",
            "title": "E o que de fato virou lei?",
            "metric": f"{total_laws} proposições",
            "body": (
                f"Na legislatura inteira (2023–2026), {total_laws} proposições de autoria dos "
                f"atuais {plural} viraram norma jurídica. Compare com o custo de manter "
                f"{count} deles."
            ),
            "source": "Câmara — desfecho de proposições",
            "enabled": True,
            "weight": 5,
        },
        {
            "id": "score-medio",
            "kind": "stat",
            "label": "Integridade",
            "emphasis": "normal",
            "title": "Score médio de integridade",
            "metric": f"{avg_score} / 1000",
            "body": (
                "O Score combina custo ao contribuinte, produção legislativa, presença, coerência "
                "e risco — sempre a partir de dados públicos. Veja a Metodologia."
            ),
            "source": "Score dos Políticos",
            "enabled": True,
            "weight": 4,
        },
        {
            "id": "reflexao-fiscalizacao",
            "kind": "reflection",
            "label": "Fiscalize",
            "emphasis": "high",
            "title": "Quem sustenta tudo isso é você",
            "metric": None,
            "body": (
                "Cada salário, cada benefício, cada cota sai do imposto que você paga. Você tem o "
                "direito de saber, comparar e cobrar resultado. Este portal organiza o que já é "
                "público — explore, questione e compartilhe."
            ),
            "source": None,
            "enabled": True,
            "weight": 1,
        },
    ]

    # Cargo-aware: ajusta o rótulo da fonte ("Câmara — …" → "Senado — …").
    if house != "Câmara":
        for card in cards:
            if isinstance(card.get("source"), str) and card["source"].startswith("Câmara —"):
                card["source"] = house + card["source"][len("Câmara"):]

    # Remove cards factuais que não se aplicam a este cargo (sem dado → não exibir):
    #  - "viraram-lei" quando não há desfecho de proposições (ex.: Senado, produção = autorias);
    #  - "recesso" quando não há análise de recesso para o cargo.
    drop = set()
    if total_laws <= 0:
        drop.add("viraram-lei")
    if recess_total <= 0:
        drop.add("recesso")
    cards = [card for card in cards if card["id"] not in drop]

    cards.extend(REFLECTION_CARDS)

    return {
        "version": 1,
        "generated_at": datetime.now(UTC).isoformat(),
        "year": year,
        "minimum_wage_monthly": minimum_wage_monthly,
        "minimum_wage_note": (
            "Valor de referência, editável — confirmar o salário mínimo oficial vigente."
        ),
        "editable": True,
        "cards": cards,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build landing insight cards from the database.")
    parser.add_argument("--database", default="data/database.json", help="Input database JSON.")
    parser.add_argument("--output", default="data/insights.json", help="Output insights JSON.")
    parser.add_argument(
        "--minimum-wage",
        type=float,
        default=DEFAULT_MINIMUM_WAGE_MONTHLY,
        help="Salário mínimo mensal de referência (editável).",
    )
    parser.add_argument("--singular", default="deputado", help="Rótulo singular do cargo.")
    parser.add_argument("--plural", default="deputados", help="Rótulo plural do cargo.")
    parser.add_argument("--house", default="Câmara", help="Nome da casa (fonte dos cards).")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    database = read_json(Path(args.database))
    payload = build_payload(
        database,
        minimum_wage_monthly=args.minimum_wage,
        singular=args.singular,
        plural=args.plural,
        house=args.house,
    )
    write_json(Path(args.output), payload)
    print(f"Wrote {len(payload['cards'])} insight cards to {args.output}")


if __name__ == "__main__":
    main()
