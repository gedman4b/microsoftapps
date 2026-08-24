"""Delegated (signed-in user) Microsoft Graph client.

Used when GRAPH_MODE=delegated. This is what actually satisfies "prompt the
user to sign in with Microsoft": the *frontend* runs the interactive OAuth
flow (MSAL.js, Authorization Code + PKCE) against Microsoft's own hosted
login page — the user's password is entered there, never in this
application — and hands the resulting Graph access token to the backend on
each request. This client does nothing with credentials at all; it just
uses whatever token it's given and calls Graph as "/me/...", so every
response is scoped to that signed-in user, whoever they are.

There's no MSAL confidential-client setup here on purpose: token
acquisition and refresh are entirely the frontend's job (see
frontend/lib/msalConfig.ts and frontend/lib/useAccessToken.ts).
"""

from app.graph.graph_http_base import BaseHttpGraphClient


class DelegatedGraphClient(BaseHttpGraphClient):
    def __init__(self, access_token: str):
        super().__init__(user_segment="me")
        self._access_token_value = access_token

    async def _access_token(self) -> str:
        return self._access_token_value
