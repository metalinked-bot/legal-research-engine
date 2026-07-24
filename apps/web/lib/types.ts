// Mirrors the API response models (apps/api/src/legal_api/schemas.py).

export type SourceType =
  | "official"
  | "official_historical"
  | "official_docket"
  | "trusted_mirror"
  | "secondary";

export interface SourceStatus {
  source_name: string;
  source_type: SourceType;
  official_url: string | null;
  is_official: boolean;
}

export interface Passage {
  chunk_id: string;
  document_id: string;
  citation: string | null;
  pin_cite: string | null;
  quote: string;
  official_url: string | null;
  source_status: SourceStatus | null;
}

export interface Authority {
  document_id: string;
  title: string;
  citation: string | null;
  court: string | null;
  court_level: string | null;
  document_type: string;
  jurisdiction: string;
  issued_at: string | null;
  precedential: boolean | null;
  source_status: SourceStatus;
  score: number | null;
  score_explanation: Record<string, number> | null;
  passages: Passage[];
}

export interface ResponseMeta {
  jurisdiction: string[];
  as_of: string | null;
  disclaimer: string;
  uncertainty: string | null;
}

export interface SearchResponse {
  query: string;
  intent: string;
  total: number;
  authorities: Authority[];
  meta: ResponseMeta;
}

export interface CitationResolution {
  raw: string;
  normalized: string | null;
  citation_type: string;
  resource_uri: string | null;
  found: boolean;
}
