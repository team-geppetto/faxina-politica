import type { Database } from "../types";
import { fmtDate, fmtNumber } from "../lib/format";
import { useOffice } from "../lib/office";

interface Source {
  name: string;
  url: string;
  what: string;
  period: string;
}

export function Methodology({ db }: { db: Database }) {
  const s = db.summary;
  const office = useOffice();
  const updated = fmtDate(db.generated_at);
  const matched = Number(s.legal_matched_count ?? 0);
  const totalCount = Number(s.deputy_count ?? db.deputies.length);
  const isSenado = office.singular === "Senador";

  const legislativeSource: Source = isSenado
    ? {
        name: "Senado Federal — Dados Abertos",
        url: "https://legis.senado.leg.br/dadosabertos/",
        what: "Senadores em exercício, CEAPS (Cota para o Exercício da Atividade Parlamentar dos Senadores, CSV anual), votações nominais e matérias de autoria.",
        period: `Gastos do ano-base ${db.year} (parcial); votações da legislatura; autorias acumuladas no mandato.`,
      }
    : {
        name: "Câmara dos Deputados — Dados Abertos",
        url: "https://dadosabertos.camara.leg.br/",
        what: "Deputados em exercício, despesas da CEAP (Cota para o Exercício da Atividade Parlamentar), eventos, discursos, proposições e votações nominais.",
        period: `Ano-base ${db.year} — despesas CEAP acumuladas no ano (parcial, ver abaixo).`,
      };

  const sources: Source[] = [
    legislativeSource,
    {
      name: "Portal da Transparência — CGU",
      url: "https://portaldatransparencia.gov.br/sancoes",
      what: "Empresas sancionadas (CEIS, CNEP e CEPIM) — usadas para sinalizar fornecedores impedidos/inidôneos que aparecem nas despesas.",
      period: "Consulta às bases vigentes no momento da apuração (amostral).",
    },
    {
      name: "Tribunal Superior Eleitoral (TSE) — Dados Abertos",
      url: "https://dadosabertos.tse.jus.br/",
      what: "Registro de candidaturas (consulta_cand) para cruzamento por nome/UF.",
      period: "Eleição de 2022 (situação de candidatura — ver limitação).",
    },
  ];

  return (
    <div className="methodology">
      <section className="panel span-2">
        <h2>Como este portal funciona</h2>
        <p className="method-lead">
          O <strong>Score dos Políticos</strong> é um projeto <strong>apartidário</strong>, sem fins
          lucrativos, que reúne e organiza <strong>exclusivamente dados públicos</strong>{" "}
          disponibilizados pelo próprio poder público (Câmara dos Deputados, Senado Federal,
          Controladoria-Geral da União e Justiça Eleitoral). Não coletamos dados privados, não fazemos juízo de valor
          pessoal e <strong>não inventamos números</strong>: cada métrica vem de uma fonte oficial,
          citada abaixo, e o código que processa os dados é aberto e reproduzível.
        </p>
        <p className="method-lead">
          O objetivo é <strong>transparência e fiscalização cidadã</strong> — tornar legível o que
          já é público. Onde há interpretação editorial (por exemplo, classificar partidos por
          orientação), isso é declarado explicitamente como aproximação, não como fato oficial.
        </p>
      </section>

      <section className="panel span-2 method-period">
        <h2>📅 Período apurado</h2>
        <ul>
          <li>
            <strong>Gasto {office.quota}:</strong> ano-base <strong>{db.year}</strong>, valores{" "}
            <strong>acumulados do início do ano até a última atualização</strong> ({updated}). Por
            isso é um total <strong>parcial do ano corrente</strong> — não um ano fechado.
          </li>
          <li>
            <strong>Custo público anual estimado:</strong> é uma{" "}
            <strong>projeção para 12 meses</strong> — subsídio + verba de gabinete + auxílio-moradia
            (valores de {db.year}) + o <strong>{office.quota} projetado para o ano</strong> (gasto
            médio dos meses já completos × 12). É uma estimativa de teto, não um valor realizado.
          </li>
          <li>
            <strong>Votações:</strong> {office.votingPeriod} (
            {fmtNumber(s.nominal_voting_count)}{" "}
            {isSenado ? "registros de voto analisados" : "votações nominais analisadas"}). No card de
            cada {office.singular.toLowerCase()} é possível ver o{" "}
            <strong>histórico individual de voto</strong> — data, descrição da matéria, o voto e o
            resultado (Aprovada/Rejeitada), incluindo ausências.
          </li>
          <li>
            <strong>Produção legislativa:</strong> {office.productionPeriod}.
          </li>
          <li>
            <strong>Gastos no recesso:</strong> janelas do recesso constitucional (Art. 57).{" "}
            {office.recessHasActivityData
              ? "Cruza o gasto da cota com atividade registrada (eventos/discursos) no período."
              : "Mede só o gasto da cota no período — este cargo não tem, na fonte oficial, um " +
                "equivalente a eventos/discursos por data para correlacionar com atividade."}
          </li>
          <li>
            <strong>Situação eleitoral (TSE):</strong> eleição de <strong>2022</strong> —{" "}
            cruzamento por nome/UF cobre <strong>{matched} de {totalCount}</strong>{" "}
            {office.plural.toLowerCase()}
            {isSenado
              ? " (o Senado é renovado em dois turnos de quatro anos; só os eleitos no pleito de referência casam)"
              : ""}
            .
          </li>
          <li>
            <strong>Sanções (Portal da Transparência):</strong>{" "}
            {isSenado
              ? "a lista CEIS varrida para a Câmara é aplicada aos fornecedores do CEAPS (amostral); varredura dedicada do Senado é um próximo passo."
              : "consulta às bases vigentes na apuração (varredura completa do CEIS)."}
          </li>
        </ul>
        <p className="method-note">
          Base gerada em <strong>{updated}</strong>. Os artefatos são estáticos: ao reprocessar, as
          datas e os totais se atualizam.
        </p>
      </section>

      <section className="panel span-2">
        <h2>Fontes dos dados (oficiais e públicas)</h2>
        <div className="source-list">
          {sources.map((src) => (
            <article className="source-card" key={src.name}>
              <h3>{src.name}</h3>
              <p>{src.what}</p>
              <p className="method-note">{src.period}</p>
              <a href={src.url} target="_blank" rel="noopener noreferrer">
                {src.url} ↗
              </a>
            </article>
          ))}
        </div>
      </section>

      <section className="panel">
        <h2>Como o score é calculado</h2>
        <p className="method-note">
          A lógica é <strong>"custo × entrega para a sociedade"</strong>: um deputado caro só mantém
          score alto se entregar valor. Todo deputado começa com <strong>1000</strong> pontos e sofre
          deduções por pilar (com teto). Os pilares de <strong>custo</strong> e <strong>produção</strong>{" "}
          são <strong>normalizados por percentil entre os pares</strong> — por isso o score espalha
          (não fica todo mundo perto de 1000).
        </p>
        <p className="score-formula">
          1000 − ( Custo<sub>máx {s.max_cost_penalty}</sub> + Produção
          <sub>máx {s.max_productivity_penalty}</sub> + Faltas<sub>máx {s.max_inefficiency_penalty}</sub>{" "}
          + Incoerência<sub>máx {s.max_incoherence_penalty}</sub> + Jurídico
          <sub>máx {s.max_legal_penalty}</sub> + Sanção<sub>máx {s.max_sanction_penalty}</sub> )
        </p>
        <ul>
          <li>
            <strong>Custo ao contribuinte:</strong> peso do <strong>custo público absoluto</strong>{" "}
            (não só o desvio da média) — quanto mais caro vs. os pares, maior a dedução.
          </li>
          <li>
            <strong>Baixa produção:</strong> pouca entrega legislativa vs. os pares — medida pelas
            <strong> proposições de autoria e seu desfecho</strong> na legislatura (2023–2026), com
            forte bônus para as que <strong>viraram lei</strong>. Quem produz/aprova menos perde mais.
          </li>
          <li>
            <strong>Faltas (plenário):</strong> ausência em votações nominais, com tolerância (até
            15% não penaliza).
          </li>
          <li>
            <strong>Incoerência partidária:</strong> divergência entre o voto e a orientação do
            partido/bloco.
          </li>
          <li>
            <strong>Risco jurídico:</strong> cruzamento com a Justiça Eleitoral (ver limitação abaixo).
          </li>
          <li>
            <strong>Fornecedor sancionado:</strong> agravante por fornecedor com sanção
            (CEIS/CNEP/CEPIM) nas despesas.
          </li>
        </ul>
        <p className="method-note">
          <strong>Em evolução:</strong> a produção já usa o <strong>desfecho das proposições</strong>{" "}
          (autoria, arquivadas e as que viraram lei) da legislatura. A próxima fase classificará por
          <strong> tema/impacto</strong> (saúde, educação, transparência; interesse público × próprio),
          de forma transparente e editorial, para refletir melhor a entrega à população.
        </p>
      </section>

      <section className="panel">
        <h2>Cobertura atual</h2>
        <ul className="coverage">
          <li>
            <b>{fmtNumber(s.deputy_count)}</b> deputados em exercício
          </li>
          <li>
            <b>{fmtNumber(s.expense_count)}</b> lançamentos de despesa CEAP processados
          </li>
          <li>
            <b>{fmtNumber(s.legal_matched_count)}</b> de {fmtNumber(s.deputy_count)} casados no TSE ·{" "}
            <b>{fmtNumber(s.legal_penalized_count)}</b> penalizados
          </li>
          <li>
            <b>{fmtNumber(s.sanction_count)}</b> sanções em{" "}
            <b>{fmtNumber(s.sanctioned_supplier_count)}</b> fornecedores distintos
          </li>
        </ul>
      </section>

      <section className="panel span-2">
        <h2>Temas e impacto — leitura ética</h2>
        <p className="method-note">
          Cada proposição tem <strong>tema(s) oficiais</strong> classificados pela própria Câmara
          (ex.: Saúde, Educação, Direitos Humanos, Finanças Públicas) — isso é <strong>fato</strong> e
          é exibido como está. Agrupamos esses temas em grandes <strong>áreas de interesse público</strong>{" "}
          apenas para leitura: esse agrupamento é <strong>editorial, aproximado, versionado e
          apartidário</strong>.
        </p>
        <p className="method-note">
          <strong>Quais proposições (não só quantas):</strong> no card de cada deputado é possível
          carregar a <strong>lista completa das proposições de autoria</strong>, agrupada por
          desfecho (<strong>viraram norma</strong>, em tramitação, arquivadas, rejeitadas…), com tipo,
          ano, tema oficial, ementa e <strong>link para a íntegra na Câmara</strong>.{" "}
          <strong>Quantidade não é qualidade</strong>: nem toda lei nova beneficia a população (muitas
          tratam de regras internas, homenagens ou interesses específicos), e propor muito não
          significa entregar valor. Por isso mostramos o <strong>texto</strong> de cada proposição
          para o cidadão julgar.
        </p>
        <p className="method-note">
          <strong>Decisão ética:</strong> o portal <strong>não rotula automaticamente</strong> uma
          proposição como "boa" ou "ruim" para o povo — esse é um juízo de valor que poderia introduzir
          viés. Por isso a camada de tema/impacto é <strong>informativa e fica separada do score</strong>{" "}
          (não altera o número). Mostramos os fatos (temas, desfecho, custo) e deixamos a interpretação
          de mérito explícita e transparente, para o cidadão julgar. Uma futura camada assistida por IA,
          se adotada, será claramente rotulada como editorial e limitada a texto — os números sempre
          virão dos dados.
        </p>
        <p className="method-note">
          <strong>Emendas parlamentares individuais (factual):</strong> do Portal da Transparência
          (<code>/api-de-dados/emendas</code>), agregamos por deputado as emendas{" "}
          <strong>individuais</strong> do ano apurado — quantidade, valores (empenhado/pago) e
          principais áreas. O casamento é por <strong>nome normalizado</strong> (alguns autores são
          senadores/bancadas ou não casam — período e cobertura rotulados). É{" "}
          <strong>informativo e fica fora do score</strong>.
        </p>
        <p className="method-note">
          <strong>Frentes parlamentares (factual):</strong> contamos quantas frentes parlamentares
          cada deputado integra (fonte: Câmara, <code>/deputados/&#123;id&#125;/frentes</code>). As
          frentes são <strong>autodeclaradas e numerosas</strong> (deputados costumam integrar
          100–200), então a contagem é apenas <strong>informativa e apartidária</strong>, e fica{" "}
          <strong>fora do score</strong>. A lista completa por deputado está no artefato{" "}
          <code>data/frentes.json</code> (auditável).
        </p>
        <p className="method-note">
          <strong>Sinal de "interesse próprio" (factual):</strong> contamos quantas proposições de
          autoria tratam de <strong>remuneração/privilégio do próprio Legislativo</strong> (subsídio,
          verba de gabinete, auxílio-moradia, cota, imunidade, foro, decoro), casando uma{" "}
          <strong>rubrica pública e versionada</strong> de termos sobre a ementa/keywords oficiais.
          É um sinal <strong>conservador</strong> (exige contexto parlamentar para evitar falsos
          positivos) e mede o <strong>tema</strong>, não a intenção — inclui tanto propostas que{" "}
          <strong>ampliam</strong> quanto as que <strong>reduzem</strong> privilégios. É{" "}
          <strong>informativo e fica fora do score</strong>.
        </p>
      </section>

      <section className="panel span-2">
        <h2>🗳️ Camada eleitoral (candidatos por cargo)</h2>
        <p className="method-note">
          A aba <strong>Eleição</strong> mostra <strong>todos os candidatos titulares</strong> (exclui
          vice e suplente) de uma eleição de referência, por <strong>cargo</strong> (Presidente,
          Governador, Senador, Deputado Federal, Estadual e Distrital) e <strong>UF</strong>, direto da
          base oficial <strong>consulta_cand</strong> do TSE (<code>cdn.tse.jus.br</code> /{" "}
          <code>dadosabertos.tse.jus.br</code>).
        </p>
        <p className="method-note">
          <strong>Elegibilidade (APTO/INAPTO):</strong> é a <strong>situação da candidatura</strong>{" "}
          registrada pelo TSE — um <strong>fato</strong>, exibido sem rótulo de mérito e{" "}
          <strong>fora do score</strong>. Diferente dos deputados em exercício (todos foram eleitos, logo
          tinham candidatura apta — o sinal jurídico "some" no mandato), por candidato a elegibilidade
          é o sinal que faz sentido para o eleitor: revela quem está{" "}
          <strong>inelegível/inapto</strong> (ex.: casos de inelegibilidade pela Lei da Ficha Limpa).
        </p>
        <p className="method-note">
          <strong>Período:</strong> prototipado com a eleição de <strong>2022</strong>; as candidaturas
          de <strong>2026</strong> só ficam públicas após o registro (agosto/2026), quando a mesma base
          será reaplicada. É uma camada <strong>informativa</strong> e não compõe o score de integridade
          dos deputados em exercício.
        </p>
      </section>

      <section className="panel span-2">
        <h2>🇧🇷 Presidente da República (perfil factual, sem score)</h2>
        <p className="method-note">
          Diferente dos deputados e senadores, o Presidente é <strong>um único titular (n=1)</strong>:
          não há pares para normalizar por percentil, então não construímos um score/gauge aqui — é um
          perfil <strong>factual</strong>.
        </p>
        <p className="method-note">
          <strong>Elegibilidade:</strong> mesma camada eleitoral do TSE acima (eleição de referência{" "}
          2022). <strong>Subsídio mensal:</strong> o <strong>Decreto Legislativo nº 172/2022</strong>{" "}
          iguala o subsídio do Presidente ao teto remuneratório dos ministros do STF — o mesmo valor de
          Deputados Federais e Ministros de Estado (não é coincidência; é o mesmo número por lei).
        </p>
        <p className="method-note">
          <strong>Produção do Executivo:</strong> o Presidente não tem CEAP/CEAPS nem votações
          nominais, mas pode emitir <strong>Medidas Provisórias (MPs)</strong> — espécie legislativa{" "}
          <strong>exclusiva</strong> do Executivo. Rastreamos o desfecho de cada MP (virou lei /
          tramitando / arquivada / rejeitada) pelos mesmos arquivos em massa da Câmara usados para os
          deputados, com a lista completa (ementa + link) disponível no card — mesmo princípio de
          "quantidade não é qualidade" das proposições dos deputados.
        </p>
        <p className="method-note">
          Não incluímos o cartão corporativo do Executivo (CPGF, Portal da Transparência): é{" "}
          <strong>gasto institucional de um órgão inteiro</strong> (múltiplos servidores/portadores),
          não o gasto pessoal do Presidente — atribuí-lo a ele seria enganoso.
        </p>
      </section>

      <section className="panel span-2">
        <h2>⚖️ Senado Federal (perfil completo por cargo)</h2>
        <p className="method-note">
          O seletor <strong>Câmara / Senado</strong> no topo troca a base exibida. Os{" "}
          <strong>81 senadores</strong> recebem o <strong>mesmo score</strong> e os mesmos cards dos
          deputados, a partir das fontes oficiais do <strong>Senado Dados Abertos</strong>
          (<code>legis.senado.leg.br/dadosabertos</code>): identificação, <strong>CEAPS</strong> (cota,
          CSV anual do portal de transparência), <strong>votações nominais</strong> e{" "}
          <strong>autorias</strong> de matérias.
        </p>
        <p className="method-note">
          <strong>Pilares no Senado:</strong> <strong>custo</strong> (subsídio + CEAPS),{" "}
          <strong>produção</strong> (matérias de autoria), <strong>ineficiência</strong> (faltas em
          votações nominais) e <strong>jurídico</strong> (elegibilidade TSE, cargo Senador). Duas
          ressalvas honestas: (1) a <strong>incoerência</strong> (voto × orientação de bloco) ainda{" "}
          <strong>não</strong> entra — a API de votações do senador não expõe a orientação, então o
          pilar fica <strong>neutro</strong>; (2) o pilar jurídico cobre só os senadores eleitos na
          eleição de referência do TSE (o Senado é renovado em dois turnos de quatro anos), os demais
          ficam sem cruzamento. Cobertura rotulada e ampliável.
        </p>
        <p className="method-note">
          <strong>Comparabilidade:</strong> a normalização por percentil é feita{" "}
          <strong>dentro de cada cargo</strong> (senador vs. senador, deputado vs. deputado) — os
          scores não misturam casas diferentes.
        </p>
      </section>

      <section className="panel span-2 method-limits">
        <h2>⚠️ Limitações e ética</h2>
        <ul>
          <li>
            <strong>Dados parciais do ano:</strong> o CEAP de {db.year} ainda está em curso — totais
            crescem ao longo do ano. Comparações são feitas sempre dentro do mesmo período.
          </li>
          <li>
            <strong>Pilar jurídico:</strong> a base do TSE usada (registro de candidatura de 2022)
            mostra que quem está no mandato teve candidatura <em>apta</em> — ela{" "}
            <strong>não revela risco jurídico atual</strong> (processos, inelegibilidades, condenações).
            Por isso as penalidades jurídicas hoje são ~0; isso é uma limitação da fonte, não um
            atestado de idoneidade.
          </li>
          <li>
            <strong>Sanções amostrais:</strong> a varredura do Portal é amostral pelos limites de uso
            da API — ausência de sanção aqui não garante inexistência de sanção.
          </li>
          <li>
            <strong>Orientação ideológica (esquerda/centro/direita):</strong> classificação{" "}
            <strong>editorial e aproximada</strong>, para leitura visual — não é um rótulo oficial.
          </li>
          <li>
            <strong>Benefícios:</strong> verba de gabinete e auxílio-moradia são{" "}
            <strong>limites/tetos</strong>, não necessariamente o valor recebido por cada deputado.
          </li>
          <li>
            <strong>Erros:</strong> dados públicos podem conter inconsistências de origem. Este
            portal não substitui as fontes oficiais — sempre confira no link original.
          </li>
        </ul>
      </section>
    </div>
  );
}
