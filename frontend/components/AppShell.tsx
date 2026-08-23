"use client";

import { useEffect, useState } from "react";
import { useMsal } from "@azure/msal-react";
import AuthGate from "@/components/AuthGate";
import MainApp from "@/components/MainApp";
import MsalRoot from "@/components/MsalRoot";
import { useAccessToken } from "@/lib/useAccessToken";
import type { GraphMode } from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const AZURE_CLIENT_ID = process.env.NEXT_PUBLIC_AZURE_CLIENT_ID;

type ShellState = "loading" | "unreachable" | GraphMode;

/**
 * Decides, before mounting anything MSAL-related, whether this app instance
 * needs Microsoft sign-in at all. mock and app_only modes render the chat
 * straight away exactly as before; delegated mode mounts MsalRoot + the
 * sign-in gate — and only if the frontend actually has a client ID
 * configured, since without one there's nothing MSAL could do.
 */
export default function AppShell() {
  const [state, setState] = useState<ShellState>("loading");

  useEffect(() => {
    fetch(`${API_BASE}/api/health`)
      .then((r) => r.json())
      .then((d) => setState(d.graph_mode as GraphMode))
      .catch(() => setState("unreachable"));
  }, []);

  if (state === "loading") {
    return (
      <div className="flex h-screen items-center justify-center bg-surface text-sm text-slate-400">
        Loading…
      </div>
    );
  }

  if (state === "unreachable") {
    return (
      <div className="flex h-screen items-center justify-center bg-surface px-6 text-center text-sm text-red-600">
        Can&rsquo;t reach the backend. Is it running on :8000?
      </div>
    );
  }

  if (state === "delegated") {
    if (!AZURE_CLIENT_ID) {
      return (
        <div className="flex h-screen items-center justify-center bg-surface px-6 text-center">
          <div className="max-w-md">
            <h1 className="text-base font-semibold text-slate-900">
              Microsoft sign-in isn&rsquo;t configured
            </h1>
            <p className="mt-2 text-sm text-slate-500">
              Backend is set to <code className="rounded bg-panel px-1 py-0.5">GRAPH_MODE=delegated</code>,
              but the frontend has no <code className="rounded bg-panel px-1 py-0.5">NEXT_PUBLIC_AZURE_CLIENT_ID</code>.
              Set it in <code className="rounded bg-panel px-1 py-0.5">frontend/.env.local</code> — see the
              README&rsquo;s &ldquo;Real interactive Microsoft sign-in&rdquo; section.
            </p>
          </div>
        </div>
      );
    }
    return (
      <MsalRoot>
        <AuthGate>
          <DelegatedMainApp />
        </AuthGate>
      </MsalRoot>
    );
  }

  // mock or app_only — no interactive sign-in needed.
  return <MainApp getToken={async () => null} />;
}

function DelegatedMainApp() {
  const { instance } = useMsal();
  const getToken = useAccessToken();

  return (
    <MainApp
      getToken={getToken}
      onSignOut={() => instance.logoutRedirect()}
    />
  );
}
