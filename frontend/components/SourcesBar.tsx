"use client";

import { useEffect, useState } from "react";
import { fetchSources } from "@/lib/streamChat";
import type { SourcesResponse } from "@/lib/types";

interface SourcesBarProps {
  getToken: () => Promise<string | null>;
  onSignOut?: () => void;
}

export default function SourcesBar({ getToken, onSignOut }: SourcesBarProps) {
  const [sources, setSources] = useState<SourcesResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    getToken()
      .then((token) => fetchSources(token))
      .then((data) => {
        if (!cancelled) setSources(data);
      })
      .catch(() => {
        if (!cancelled) setError("Backend not reachable. Is it running on :8000?");
      });
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <aside className="flex h-full w-72 shrink-0 flex-col border-r border-border bg-panel p-4">
      <div className="mb-6">
        <h1 className="text-sm font-semibold tracking-tight text-slate-900">
          M365 Assistant
        </h1>
        <p className="mt-0.5 text-xs text-slate-500">Claude + Microsoft Graph</p>
      </div>

      {error && <p className="text-xs text-red-600">{error}</p>}

      {sources && (
        <>
          <div className="mb-6">
            <div
              className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium ${
                sources.graph_mode === "mock"
                  ? "bg-amber-100 text-amber-800"
                  : "bg-emerald-100 text-emerald-800"
              }`}
            >
              <span
                className={`h-1.5 w-1.5 rounded-full ${
                  sources.graph_mode === "mock" ? "bg-amber-500" : "bg-emerald-500"
                }`}
              />
              {sources.graph_mode === "mock"
                ? "Mock data"
                : sources.graph_mode === "delegated"
                  ? "Live Microsoft Graph (signed in)"
                  : "Live Microsoft Graph (app-only)"}
            </div>
          </div>

          {sources.signed_in_as && (
            <div className="mb-6">
              <p className="mb-2 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                Signed in as
              </p>
              <p className="text-sm text-slate-800">{sources.signed_in_as.display_name}</p>
              <p className="text-xs text-slate-500">{sources.signed_in_as.job_title}</p>
              <p className="text-xs text-slate-500">{sources.signed_in_as.email}</p>
            </div>
          )}

          {sources.connectors && (
            <div>
              <p className="mb-2 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                Connected sources
              </p>
              <ul className="flex flex-col gap-1.5">
                {sources.connectors.map((c) => (
                  <li
                    key={c.name}
                    className="flex items-center gap-2 rounded-md px-2 py-1.5 text-sm text-slate-600"
                  >
                    <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                    {c.name}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </>
      )}

      <div className="mt-auto flex flex-col gap-3 pt-4">
        {onSignOut && (
          <button
            onClick={onSignOut}
            className="self-start text-xs font-medium text-slate-500 underline-offset-2 hover:text-slate-800 hover:underline"
          >
            Sign out
          </button>
        )}
        <p className="text-[11px] leading-relaxed text-slate-400">
          Ask about documents, contracts, policies, calendar, mail, or Teams
          discussions across the company.
        </p>
      </div>
    </aside>
  );
}
