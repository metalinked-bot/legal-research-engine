import type { SourceStatus, SourceType } from "@/lib/types";

const LABELS: Record<SourceType, string> = {
  official: "Official",
  official_historical: "Official (historical)",
  official_docket: "Official docket",
  trusted_mirror: "Trusted mirror",
  secondary: "Secondary",
};

const STYLES: Record<SourceType, string> = {
  official: "bg-emerald-100 text-emerald-800 border-emerald-300",
  official_historical: "bg-sky-100 text-sky-800 border-sky-300",
  official_docket: "bg-indigo-100 text-indigo-800 border-indigo-300",
  trusted_mirror: "bg-amber-100 text-amber-800 border-amber-300",
  secondary: "bg-slate-100 text-slate-700 border-slate-300",
};

export function SourceBadge({ status }: { status: SourceStatus }) {
  const type = status.source_type;
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium ${STYLES[type]}`}
      title={`Source: ${status.source_name}`}
    >
      {LABELS[type]}
      <span className="text-[10px] opacity-70">· {status.source_name}</span>
    </span>
  );
}
