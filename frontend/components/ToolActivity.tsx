import type { ToolActivityItem } from "@/lib/types";
import { TOOL_LABELS } from "@/lib/types";

export default function ToolActivity({ items }: { items: ToolActivityItem[] }) {
  if (items.length === 0) return null;

  return (
    <div className="mb-2 flex flex-col gap-1.5">
      {items.map((item) => (
        <div
          key={item.id}
          className="flex items-center gap-2 rounded-md border border-border bg-panel px-2.5 py-1.5 text-xs text-slate-600"
        >
          {item.status === "running" ? (
            <span className="h-2 w-2 animate-pulse rounded-full bg-amber-500" />
          ) : (
            <span className="h-2 w-2 rounded-full bg-emerald-500" />
          )}
          <span className="font-medium text-slate-800">
            {TOOL_LABELS[item.name] ?? item.name}
          </span>
          {inputSummary(item) && (
            <span className="text-slate-400">&mdash; {inputSummary(item)}</span>
          )}
          {item.status === "done" && item.summary && (
            <span className="ml-auto text-slate-400">{item.summary}</span>
          )}
        </div>
      ))}
    </div>
  );
}

function inputSummary(item: ToolActivityItem): string | null {
  const query = item.input?.query ?? item.input?.document_id ?? item.input?.email_id;
  return typeof query === "string" ? `"${query}"` : null;
}
