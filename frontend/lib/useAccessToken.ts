"use client";

import { useCallback } from "react";
import { InteractionRequiredAuthError } from "@azure/msal-browser";
import { useMsal } from "@azure/msal-react";
import { loginRequest } from "./msalConfig";

/**
 * Returns a function that resolves to a Graph access token for the signed-in
 * account, silently refreshing it via the cached refresh token when needed.
 * If silent acquisition needs fresh user interaction (e.g. a new scope
 * needs consent), it falls back to a redirect — the caller won't get a
 * token back from that call since the page is about to navigate away.
 */
export function useAccessToken(): () => Promise<string | null> {
  const { instance, accounts } = useMsal();

  return useCallback(async () => {
    const account = accounts[0];
    if (!account) return null;

    try {
      const result = await instance.acquireTokenSilent({ ...loginRequest, account });
      return result.accessToken;
    } catch (err) {
      if (err instanceof InteractionRequiredAuthError) {
        await instance.acquireTokenRedirect({ ...loginRequest, account });
        return null;
      }
      throw err;
    }
  }, [instance, accounts]);
}
