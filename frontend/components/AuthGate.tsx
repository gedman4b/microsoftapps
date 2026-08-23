"use client";

import { useMsal, useIsAuthenticated } from "@azure/msal-react";
import { loginRequest } from "@/lib/msalConfig";

/**
 * Gates its children behind Microsoft sign-in. Clicking the button does a
 * full-page redirect to Microsoft's own hosted login page — the user's
 * Microsoft password is entered there, never in this app.
 */
export default function AuthGate({ children }: { children: React.ReactNode }) {
  const { instance } = useMsal();
  const isAuthenticated = useIsAuthenticated();

  if (!isAuthenticated) {
    return (
      <div className="flex h-screen flex-col items-center justify-center gap-5 bg-surface px-6 text-center">
        <div>
          <h1 className="text-lg font-semibold text-slate-900">Sign in required</h1>
          <p className="mt-1 max-w-sm text-sm text-slate-500">
            This assistant reads your real SharePoint, mail, calendar, and Teams
            data — sign in with your Microsoft account to continue.
          </p>
        </div>
        <button
          onClick={() => instance.loginRedirect(loginRequest)}
          className="flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-500"
        >
          <MicrosoftLogo />
          Sign in with Microsoft
        </button>
        <p className="max-w-sm text-xs text-slate-400">
          You&rsquo;ll be taken to Microsoft&rsquo;s own login page — this app never
          sees your password.
        </p>
      </div>
    );
  }

  return <>{children}</>;
}

function MicrosoftLogo() {
  return (
    <svg width="16" height="16" viewBox="0 0 21 21" aria-hidden="true">
      <rect x="1" y="1" width="9" height="9" fill="#f25022" />
      <rect x="11" y="1" width="9" height="9" fill="#7fba00" />
      <rect x="1" y="11" width="9" height="9" fill="#00a4ef" />
      <rect x="11" y="11" width="9" height="9" fill="#ffb900" />
    </svg>
  );
}
