import type { CitationResolution, SearchResponse } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface SearchParams {
  query: string;
  jurisdiction?: string[];
  documentTypes?: string[];
  asOf?: string | null;
  precedentialOnly?: boolean;
  limit?: number;
}

export async function search(params: SearchParams): Promise<SearchResponse> {
  const res = await fetch(`${API_URL}/v1/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query: params.query,
      jurisdiction: params.jurisdiction ?? [],
      document_types: params.documentTypes ?? [],
      as_of: params.asOf ?? null,
      precedential_only: params.precedentialOnly ?? false,
      include_passages: true,
      limit: params.limit ?? 20,
    }),
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`search failed: ${res.status}`);
  return res.json();
}

export async function resolveCitation(citation: string): Promise<CitationResolution> {
  const res = await fetch(`${API_URL}/v1/citations/${encodeURIComponent(citation)}`, {
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`citation lookup failed: ${res.status}`);
  return res.json();
}

export { API_URL };
