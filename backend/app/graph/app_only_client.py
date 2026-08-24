"""App-only (service-account) Microsoft Graph client.

Used when GRAPH_MODE=app_only. Auth is the OAuth2 client-credentials flow
via MSAL against your Azure AD app registration — no user ever signs in;
the app always acts as whichever mailbox GRAPH_USER_UPN names. This is the
right shape for a background job or a service acting on behalf of one fixed
mailbox, but it never prompts anyone for a password — for that, see
GRAPH_MODE=delegated (app/graph/delegated_client.py) instead.

Required Azure AD app registration setup:
  1. App registration in Azure AD, note the Application (client) ID and
     Directory (tenant) ID.
  2. Create a client secret (Certificates & secrets).
  3. Grant **application** (not delegated) API permissions on Microsoft
     Graph: Sites.Read.All, Mail.Read, Calendars.Read, ChannelMessage.Read.All,
     User.Read.All — then have a tenant admin click "Grant admin consent".
  4. Put the four values in backend/.env (see .env.example) and set
     GRAPH_MODE=app_only.
"""

import time

import msal

from app.config import Settings
from app.graph.graph_http_base import BaseHttpGraphClient

GRAPH_SCOPE = ["https://graph.microsoft.com/.default"]


class AppOnlyGraphClient(BaseHttpGraphClient):
    def __init__(self, settings: Settings):
        if not (
            settings.azure_tenant_id
            and settings.azure_client_id
            and settings.azure_client_secret
            and settings.graph_user_upn
        ):
            raise RuntimeError(
                "GRAPH_MODE=app_only requires AZURE_TENANT_ID, AZURE_CLIENT_ID, "
                "AZURE_CLIENT_SECRET, and GRAPH_USER_UPN to be set. See "
                "backend/.env.example."
            )
        super().__init__(user_segment=f"users/{settings.graph_user_upn}")
        self._msal_app = msal.ConfidentialClientApplication(
            client_id=settings.azure_client_id,
            client_credential=settings.azure_client_secret,
            authority=f"https://login.microsoftonline.com/{settings.azure_tenant_id}",
        )
        self._token: str | None = None
        self._token_expires_at: float = 0.0

    async def _access_token(self) -> str:
        if self._token and time.time() < self._token_expires_at - 60:
            return self._token
        result = self._msal_app.acquire_token_for_client(scopes=GRAPH_SCOPE)
        if "access_token" not in result:
            raise RuntimeError(
                f"Failed to acquire Graph token: {result.get('error_description', result)}"
            )
        self._token = result["access_token"]
        self._token_expires_at = time.time() + result.get("expires_in", 3600)
        return self._token
