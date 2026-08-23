import type { Configuration, RedirectRequest } from "@azure/msal-browser";
import { LogLevel } from "@azure/msal-browser";

/**
 * MSAL.js drives the whole interactive sign-in: clicking "Sign in with
 * Microsoft" navigates the browser to Microsoft's own hosted login page
 * (login.microsoftonline.com) via the Authorization Code + PKCE flow. The
 * user's password is entered there, on Microsoft's domain — this
 * application never sees it, only ever receives a short-lived access
 * token after the redirect completes.
 *
 * Requires an Azure AD app registration (platform: Single-page application)
 * — see the root README "Real interactive Microsoft sign-in" section for
 * exact setup steps. NEXT_PUBLIC_AZURE_CLIENT_ID must be set for any of
 * this to activate; AppShell checks for that before ever mounting MSAL.
 */
export const msalConfig: Configuration = {
  auth: {
    clientId: process.env.NEXT_PUBLIC_AZURE_CLIENT_ID ?? "",
    authority: `https://login.microsoftonline.com/${
      process.env.NEXT_PUBLIC_AZURE_TENANT_ID ?? "organizations"
    }`,
    redirectUri: typeof window !== "undefined" ? window.location.origin : undefined,
    postLogoutRedirectUri: typeof window !== "undefined" ? window.location.origin : undefined,
  },
  cache: {
    // sessionStorage (not localStorage) so signing out of the tab actually
    // clears the session rather than persisting across browser restarts.
    cacheLocation: "sessionStorage",
    storeAuthStateInCookie: false,
  },
  system: {
    loggerOptions: {
      loggerCallback: (level, message, containsPii) => {
        if (containsPii) return;
        if (level === LogLevel.Error) console.error("[msal]", message);
      },
    },
  },
};

// Delegated Graph permissions the tools in backend/app/tools.py need.
// Some of these (especially ChannelMessage.Read.All) commonly require a
// tenant admin to grant consent — see the README for what to do if consent
// fails for one of them.
export const GRAPH_SCOPES = [
  "User.Read",
  "Sites.Read.All",
  "Mail.Read",
  "Calendars.Read",
  "ChannelMessage.Read.All",
];

export const loginRequest: RedirectRequest = {
  scopes: GRAPH_SCOPES,
  loginHint: process.env.NEXT_PUBLIC_LOGIN_HINT || undefined,
};
