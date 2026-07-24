"use client";

import { useState } from "react";

import { API_URL } from "@/lib/api";

interface CompareResult {
  citation: string | null;
  version_a: { text?: string } | null;
  version_b: { text?: string } | null;
  redline: string | null;
  responsible_public_law: string | null;
  effective_date: string | null;
  meta: { disclaimer: string };
}

export default function ComparePage() {
  const [citation, setCitation] = useState("");
  const [asOfA, setAsOfA] = useState("");
  const [asOfB, setAsOfB] = useState("");
  const [result, setResult] = useState<CompareResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function runCompare(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await fetch(`${API_URL}/v1/compare`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          citation,
          as_of_a: asOfA || null,
          as_of_b: asOfB || null,
        }),
      });
      if (!res.ok) throw new Error(`compare failed: ${res.status}`);
      setResult(await res.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Compare failed. Is the API running?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1 className="font-serif text-2xl font-bold text-ink">Compare versions</h1>
      <p className="mt-1 text-slate-600">
        See how a statutory or regulatory provision changed between two dates
        (side-by-side / redline), with the responsible public law and effective date.
      </p>

      <form onSubmit={runCompare} className="mt-6 space-y-3">
        <input
          value={citation}
          onChange={(e) => setCitation(e.target.value)}
          placeholder="e.g. 47 U.S.C. § 230"
          className="w-full rounded-lg border border-slate-300 px-4 py-3 focus:border-ink focus:outline-none"
        />
        <div className="flex gap-3">
          <label className="flex-1 text-sm text-slate-600">
            As of (A)
            <input
              type="date"
              value={asOfA}
              onChange={(e) => setAsOfA(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-ink focus:outline-none"
            />
          </label>
          <label className="flex-1 text-sm text-slate-600">
            As of (B)
            <input
              type="date"
              value={asOfB}
              onChange={(e) => setAsOfB(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-ink focus:outline-none"
            />
          </label>
        </div>
        <button
          type="submit"
          disabled={loading}
          className="rounded-lg bg-ink px-6 py-3 font-medium text-white hover:bg-slate-700 disabled:opacity-50"
        >
          {loading ? "Comparing…" : "Compare"}
        </button>
      </form>

      {error && (
        <p className="mt-6 rounded-lg bg-red-50 p-4 text-sm text-red-700">{error}</p>
      )}

      {result && (
        <div className="mt-8">
          {result.responsible_public_law && (
            <p className="mb-3 text-sm text-slate-600">
              Changed by <strong>{result.responsible_public_law}</strong>
              {result.effective_date && ` · effective ${result.effective_date}`}
            </p>
          )}
          <div className="grid gap-4 sm:grid-cols-2">
            <VersionColumn label={`Version A${asOfA ? ` (${asOfA})` : ""}`} text={result.version_a?.text} />
            <VersionColumn label={`Version B${asOfB ? ` (${asOfB})` : ""}`} text={result.version_b?.text} />
          </div>
          {!result.version_a && !result.version_b && (
            <p className="mt-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-800">
              No versions found. Version history requires a populated corpus.
            </p>
          )}
        </div>
      )}
    </div>
  );
}

function VersionColumn({ label, text }: { label: string; text?: string }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4">
      <h2 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
        {label}
      </h2>
      <p className="whitespace-pre-wrap font-serif text-sm text-ink">
        {text ?? "—"}
      </p>
    </div>
  );
}
