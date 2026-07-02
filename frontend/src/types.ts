export interface Score {
  integrity: number;
  total_penalty: number;
  cost_penalty: number;
  max_cost_penalty: number;
  cost_percentile: number;
  productivity_penalty: number;
  max_productivity_penalty: number;
  productivity_percentile: number | null;
  sanction_penalty: number;
  max_sanction_penalty: number;
  legal_penalty: number;
  inefficiency_penalty: number;
  incoherence_penalty: number;
  max_legal_penalty: number;
  max_inefficiency_penalty: number;
  max_incoherence_penalty: number;
  // Compatibilidade (rankings/cards legados): fiscal = custo + sanção.
  fiscal_penalty: number;
  base_fiscal_penalty: number;
  sanctioned_supplier_penalty: number;
  max_fiscal_penalty: number;
}

export interface Fiscal {
  year: number | null;
  total_net_expenses: number | null;
  overall_average_ratio: number | null;
  state_average_ratio: number | null;
  party_average_ratio: number | null;
  top_supplier_key: string | null;
  top_supplier_net_expenses: number | null;
  top_supplier_share: number | null;
  sanctioned_supplier_count: number;
  sanction_evidence: SanctionEvidence[];
}

export interface SanctionEvidence {
  supplier_tax_id: string;
  supplier_name: string | null;
  total_net_expenses: number;
  document_count: number;
  sanctions: { source?: string; sanction_type?: string | null }[];
}

export interface Voting {
  nominal_voting_count: number | null;
  votes_cast: number | null;
  absences: number | null;
  absence_rate: number | null;
  participation_rate: number | null;
  party_divergence_rate: number | null;
  has_sufficient_sample: boolean;
}

export interface LegalFinding {
  type: string;
  points: number;
}

export interface Legal {
  status: string;
  legal_penalty: number;
  findings: LegalFinding[];
  tse_candidate: Record<string, unknown> | null;
}

export interface Compensation {
  salary?: { monthly_gross?: number | null };
  ceap?: { year_to_date_reimbursed?: number | null };
  office_staff_budget?: { monthly_limit?: number | null };
  housing_allowance?: { monthly_limit?: number | null };
  estimated_public_cost?: { annual_max_with_office_and_housing?: number | null };
  year?: number;
}

export interface Performance {
  productivity_index?: number | null;
  event_count?: number | null;
  speech_count?: number | null;
  authored_proposition_count?: number | null;
  committee_membership_count?: number | null;
}

export interface Legislative {
  authored_substantive?: number;
  became_law?: number;
  archived?: number;
  rejected?: number;
  withdrawn?: number;
  pending?: number;
  output_index?: number;
  self_interest_count?: number;
  top_themes?: string[];
  themes?: { theme: string; count: number }[];
}

export interface Proposition {
  id: number;
  type?: string | null;
  numero?: number | string | null;
  ano?: number | null;
  ementa?: string | null;
  theme?: string | null;
  outcome: string;
  url: string;
}

export interface Deputy {
  id: number;
  name: string;
  civil_name: string | null;
  party: string;
  state: string;
  photo_url: string | null;
  status: string | null;
  score: Score;
  fiscal: Fiscal;
  voting: Voting;
  legal: Legal;
  compensation: Compensation;
  performance: Performance;
  legislative?: Legislative;
  frentes_count?: number;
  emendas?: Emendas;
  social_media?: string[];
  recess_analysis?: RecessAnalysis;
}

export interface Emendas {
  count: number;
  valor_empenhado: number;
  valor_pago: number;
  top_funcoes?: string[];
}

export interface RecessAnalysis {
  recess_expenses: number;
  non_recess_expenses?: number;
  recess_expense_share?: number;
  recess_document_count?: number;
  recess_activity_count?: number | null;
  recess_spend_per_activity?: number | null;
  recess_signal?: string;
}

/** Um voto nominal do parlamentar (data/votes[_senado]/<id>.json). */
export interface VoteRecord {
  date: string | null;
  description: string | null;
  matter?: string | null;
  ementa?: string | null;
  result: string | null;
  vote: string;
}

export interface Summary {
  deputy_count: number;
  expense_count: number;
  overall_average_net_expenses: number;
  sanction_count: number;
  sanctioned_supplier_count: number;
  legal_status: string;
  legal_matched_count: number;
  legal_penalized_count: number;
  nominal_voting_count: number;
  total_recess_expenses: number;
  max_cost_penalty: number;
  max_productivity_penalty: number;
  max_sanction_penalty: number;
  max_fiscal_penalty: number;
  max_legal_penalty: number;
  max_inefficiency_penalty: number;
  max_incoherence_penalty: number;
  [key: string]: unknown;
}

export interface Database {
  version: string;
  generated_at: string;
  year: number;
  emendas_year?: number | null;
  summary: Summary;
  deputies: Deputy[];
  rankings: Record<string, unknown[]>;
}

export type ScoreBand = "high" | "medium" | "low";

// ---- Camada eleitoral (FEAT-04 Fase 2): candidatos por cargo/UF do TSE ----

export interface ElectoralStateCount {
  uf: string;
  total: number;
  apto: number;
  inapto: number;
  elected?: number;
}

export interface ElectoralPosition {
  code: number;
  slug: string;
  label: string;
  total: number;
  apto: number;
  inapto: number;
  elected?: number;
  states: ElectoralStateCount[];
}

export interface ElectoralIndex {
  status: string;
  year: number | null;
  candidate_count: number;
  apto_count: number;
  inapto_count: number;
  positions: ElectoralPosition[];
  methodology?: Record<string, string>;
}

export interface Candidate {
  sq_candidate: string | null;
  name: string | null;
  ballot_name: string | null;
  party: string | null;
  state: string | null;
  candidacy_status: string | null;
  election_result: string | null;
}

// ---- Perfil do Presidente (FEAT-36 — factual, sem score): data/president.json ----

export interface PresidentProfile {
  name: string | null;
  ballot_name: string | null;
  party: string | null;
  state: string | null;
  candidacy_status: string | null;
  election_result: string | null;
  election_year: number | null;
}

export interface PresidentData {
  term_years: number[];
  profile: PresidentProfile;
  compensation: {
    monthly_salary: number;
    source_note: string;
  };
  executive_production: {
    issued: number;
    became_law: number;
    archived: number;
    rejected: number;
    withdrawn: number;
    pending: number;
    propositions: Proposition[];
  };
}
