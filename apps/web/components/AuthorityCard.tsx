import Link from "next/link";

import type { Authority } from "@/lib/types";
import { SourceBadge } from "./SourceBadge";

export function AuthorityCard({ authority }: { authority: Authority }) {
  return (
    <article className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-2 flex items-start justify-between gap-3">
        <div>
          <h3 className="font-serif text-lg font-semibold text-ink">
            <Link href={`/document/${encodeURIComponent(authority.document_id)}`} className="hover:underline">
              {authority.title}
            </Link>
          </h3>
          {authority.citation && (
            <p className="text-sm font-medium text-slate-600">{authority.citation}</p>
          )}
        </div>
        <SourceBadge status={authority.source_status} />
      </div>

      <dl className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-500">
        {authority.court && <span>{authority.court}</span>}
        <span className="uppercase tracking-wide">{authority.document_type}</span>
        <span>{authority.jurisdiction}</span>
        {authority.issued_at && <span>{authority.issued_at}</span>}
        {authority.precedential != null && (
          <span>{authority.precedential ? "Precedential" : "Non-precedential"}</span>
        )}
      </dl>

      {authority.passages.length > 0 && (
        <blockquote className="mt-3 border-l-2 border-slate-300 pl-3 text-sm italic text-slate-700">
          {authority.passages[0].quote}
          {authority.passages[0].pin_cite && (
            <span className="not-italic text-slate-400"> — {authority.passages[0].pin_cite}</span>
          )}
        </blockquote>
      )}
    </article>
  );
}
