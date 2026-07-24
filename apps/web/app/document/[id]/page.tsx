import Link from "next/link";

import { API_URL } from "@/lib/api";

async function fetchDocument(id: string) {
  try {
    const res = await fetch(`${API_URL}/v1/documents/${encodeURIComponent(id)}`, {
      cache: "no-store",
    });
    if (!res.ok) return null;
    return res.json();
  } catch {
    return null;
  }
}

export default async function DocumentPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const doc = await fetchDocument(id);

  return (
    <div>
      <Link href="/" className="text-sm text-slate-500 hover:text-ink">
        ← Back to search
      </Link>

      {!doc ? (
        <div className="mt-6 rounded-lg border border-slate-200 bg-white p-8 text-center">
          <h1 className="font-serif text-xl font-semibold text-ink">Document unavailable</h1>
          <p className="mt-2 text-sm text-slate-600">
            <span className="font-mono">{id}</span> could not be loaded. The corpus may
            not be populated yet in this deployment.
          </p>
        </div>
      ) : (
        <article className="mt-6 rounded-lg border border-slate-200 bg-white p-8">
          <h1 className="font-serif text-2xl font-bold text-ink">{doc.title}</h1>
          {doc.citation && <p className="text-slate-600">{doc.citation}</p>}
          {doc.official_url && (
            <a
              href={doc.official_url}
              target="_blank"
              rel="noreferrer"
              className="mt-2 inline-block text-sm text-sky-700 hover:underline"
            >
              Open official source ↗
            </a>
          )}
          <div className="prose mt-6 max-w-none whitespace-pre-wrap font-serif text-ink">
            {doc.text}
          </div>
        </article>
      )}
    </div>
  );
}
