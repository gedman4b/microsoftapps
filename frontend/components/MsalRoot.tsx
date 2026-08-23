"use client";

import { useEffect, useMemo, useState } from "react";
import { PublicClientApplication } from "@azure/msal-browser";
import { MsalProvider } from "@azure/msal-react";
import { msalConfig } from "@/lib/msalConfig";

export default function MsalRoot({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false);

  // Constructed lazily, client-side only: msal-browser touches `window` at
  // construction time, which doesn't exist during Next's server render.
  // Guarding with typeof window keeps this component's SSR output ("Loading…")
  // identical to its first client render, so hydration matches.
  const instance = useMemo(() => {
    if (typeof window === "undefined") return null;
    return new PublicClientApplication(msalConfig);
  }, []);

  useEffect(() => {
    if (!instance) return;
    let cancelled = false;
    instance.initialize().then(async () => {
      // Completes the redirect back from login.microsoftonline.com, if
      // that's how we got here.
      const result = await instance.handleRedirectPromise();
      const account = result?.account ?? instance.getAllAccounts()[0];
      if (account) instance.setActiveAccount(account);
      if (!cancelled) setReady(true);
    });
    return () => {
      cancelled = true;
    };
  }, [instance]);

  if (!instance || !ready) {
    return (
      <div className="flex h-screen items-center justify-center bg-surface text-sm text-slate-400">
        Loading…
      </div>
    );
  }

  return <MsalProvider instance={instance}>{children}</MsalProvider>;
}
