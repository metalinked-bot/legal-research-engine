"use client";

import { useState } from "react";

import { AuthorityCard } from "@/components/AuthorityCard";
import { resolveCitation, search } from "@/lib/api";
import type { CitationResolution, SearchResponse } from "@/lib/types";

const EXAMPLES = [
  "What elements must the government prove under the Computer Fraud and Abuse Act?",
  "18 U.S.C. § 1030",
  "cases interpreting exceeds authorized access",
  "What did 47 U.S.C. § 230 say on January 1, 2018?",
];

export default function HomePage() {
  const [query, setQuery] = useState("");
  const [asOf, setAsOf] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [results, setResults] = useState<SearchResponse | null>(null);
  const [citation, setCitation] = useState<CitationResolution | null>(null);

  async function runSearch(q: string) {
    if (!q.trim()) return;
    setLoading(true);
    setError(null);
    setResults(null);
    setCitation(null);
    try {
      // Deterministic citation lookup runs first (spec section 8, step 3).
      const cite = await resolveCitation(q).catch(() => null);
      if (cite && cite.normalized) setCitation(cite);
      const res = await search({ query: q, asOf: asOf || null });
      setResults(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Search failed. Is the API running?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <section className="mb-8 text-center">
        <h1 className="font-serif text-3xl font-bold text-ink">
          Ask a legal question. Get grounded authorities.
        </h1>
        <p className="mx-auto mt-2 max-w-2xl text-slate-600">
          Search federal statutes, regulations, and case law. Every result links back
          to an authoritative source with a source-status badge and pinpoint citation.
        </p>
      </section>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          void runSearch(query);
        }}
        className="mx-auto max-w-3xl"
      >
        <div className="flex flex-col gap-3 sm:flex-row">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g. elements of the Computer Fraud and Abuse Act"
            className="flex-1 rounded-lg border border-slate-300 px-4 py-3 text-ink shadow-sm focus:border-ink focus:outline-none"
          />
          <input
            type="date"
            value={asOf}
            onChange={(e) => setAsOf(e.target.value)}
            title="As of date (point-in-time research)"
            className="rounded-lg border border-slate-300 px-3 py-3 text-slate-600 focus:border-ink focus:outline-none"
          />
          <button
            type="submit"
            disabled={loading}
            className="rounded-lg bg-ink px-6 py-3 font-medium text-white transition hover:bg-slate-700 disabled:opacity-50"
          >
            {loading ? "Searching…" : "Search"}
          </button>
        </div>
      </form>

      <div className="mx-auto mt-4 flex max-w-3xl flex-wrap justify-center gap-2">
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            onClick={() => {
              setQuery(ex);
              void runSearch(ex);
            }}
            className="rounded-full border border-slate-300 bg-white px-3 py-1 text-xs text-slate-600 hover:border-ink hover:text-ink"
          >
            {ex}
          </button>
        ))}
      </div>

      {error && (
        <p className="mx-auto mt-6 max-w-3xl rounded-lg bg-red-50 p-4 text-center text-sm text-red-700">
          {error}
        </p>
      )}

      {citation && (
        <div className="mx-auto mt-8 max-w-3xl rounded-lg border border-emerald-200 bg-emerald-50 p-4">
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">
            Citation recognized
          </p>
          <p className="mt-1 font-serif text-lg text-ink">{citation.normalized}</p>
          <p className="text-xs text-slate-500">
            {citation.citation_type}
            {citation.resource_uri ? ` · ${citation.resource_uri}` : ""}
            {!citation.found && " · not yet in the corpus"}
          </p>
        </div>
      )}

      {results && (
        <section className="mx-auto mt-8 max-w-3xl">
          <div className="mb-4 flex items-center justify-between text-sm text-slate-500">
            <span>
              {results.total} authorit{results.total === 1 ? "y" : "ies"} · intent:{" "}
              <span className="font-medium">{results.intent}</span>
            </span>
            {results.meta.as_of && <span>as of {results.meta.as_of}</span>}
          </div>

          {results.meta.uncertainty && (
            <p className="mb-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-800">
              {results.meta.uncertainty}
            </p>
          )}

          <div className="space-y-4">
            {results.authorities.map((a) => (
              <AuthorityCard key={a.document_id} authority={a} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
