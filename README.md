# M365 Assistant — Claude API × Microsoft Graph

A chat assistant that answers questions by searching and reading across a
company's Microsoft 365 environment — SharePoint document libraries, Outlook
mail, Calendar, and Teams channel messages — using Claude's tool-use (function
calling) to decide what to look up and ground its answers in the results.

Built as a demonstration of integrating Claude with enterprise systems:
Python/FastAPI backend, Next.js/TypeScript frontend, and a Microsoft Graph
integration layer that runs against realistic mock data out of the box and
swaps to a live, Microsoft-authenticated Graph connection with a config
change, not a rewrite.

## Architecture

```
┌─────────────────┐   ndjson stream    ┌──────────────────┐
│  Next.js (TS)    │◄──────────────────┤  FastAPI (Python) │
│  Chat UI         │──── POST /chat ───►│  Claude tool-use  │
└─────────────────┘                    │  agentic loop     │
                                        └─────────┬─────────┘
                                                   │ GraphClient interface
                             ┌─────────────────────┼─────────────────────┐
                             │                     │                     │
                      MockGraphClient      AppOnlyGraphClient    DelegatedGraphClient
                    (in-memory fixtures)    (MSAL client-creds)   (token from signed-in user)
                     GRAPH_MODE=mock        GRAPH_MODE=app_only    GRAPH_MODE=delegated
```

**The integration boundary is `GraphClient`** (`backend/app/graph/base.py`), a
`Protocol` with three implementations, selected by `GRAPH_MODE`:

- **`MockGraphClient`** (`mock`, the default) — realistic fixture data for a
  fictional company (Nova Retail Group): SharePoint sites/documents, emails,
  calendar events, Teams messages. No Azure tenant, no network calls.
- **`DelegatedGraphClient`** (`delegated`) — real Microsoft 365 data, acting
  as whichever user actually signed in. The frontend runs an interactive
  Microsoft login (MSAL.js, redirect to `login.microsoftonline.com`) and
  hands the resulting Graph access token to the backend on each request; this
  client just uses that token against `/me/...` endpoints. **This is the mode
  that prompts for a real Microsoft sign-in** — see below.
- **`AppOnlyGraphClient`** (`app_only`) — a fixed service-account identity via
  MSAL's client-credentials flow, no interactive login, always acts as one
  configured mailbox (`GRAPH_USER_UPN`).

All three share the same Graph endpoint logic in
`backend/app/graph/graph_http_base.py` — the only thing that differs between
`app_only` and `delegated` is how the bearer token is obtained and whose
identity `/me` resolves to.

Claude never talks to Graph directly. It calls tools defined in
`backend/app/tools.py` (`search_sharepoint_documents`, `read_document`,
`search_emails`, `get_calendar_events`, `search_teams_messages`, ...); the
backend dispatches each tool call to whichever `GraphClient` is active and
feeds the result back to Claude. The agentic loop
(`backend/app/claude_chat.py`) streams text to the frontend as it's generated
and emits `tool_call` / `tool_result` events so the UI can show what the
assistant is doing in real time (e.g. "Searching SharePoint — found 2
documents").

## Running it

### Backend

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then set ANTHROPIC_API_KEY
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Open `http://localhost:3000`. With `GRAPH_MODE=mock` (the default) it's fully
usable immediately — try one of the suggested questions, which are answerable
from the fixture data in `backend/app/graph/fixtures.py`.

## Real interactive Microsoft sign-in (delegated)

This is the mode where the app actually prompts for a Microsoft login: the
user clicks "Sign in with Microsoft," is redirected to Microsoft's own
hosted login page, and enters their real password **there** — this
application never receives it, only a short-lived OAuth access token after
the redirect completes. That's the only correct way to do this; a custom
in-app password field would be a phishing pattern, not authentication.

### 1. Register an app in Azure AD (Entra ID)

You (or whoever administers the target tenant, e.g. `captechu.edu`) need to
do this — it requires your own Azure/Entra portal access:

1. Go to **portal.azure.com** → **Microsoft Entra ID** → **App registrations**
   → **New registration**.
2. Name it anything, e.g. "M365 Claude Assistant".
3. Supported account types: **Accounts in this organizational directory
   only** (single-tenant), unless you specifically want other tenants to be
   able to sign in.
4. **Redirect URI**: platform **Single-page application (SPA)**, URI
   `http://localhost:3000`.
5. Create the registration, then copy the **Application (client) ID** and
   **Directory (tenant) ID** from the Overview page.
6. Go to **API permissions** → **Add a permission** → **Microsoft Graph** →
   **Delegated permissions**, and add: `User.Read`, `Sites.Read.All`,
   `Mail.Read`, `Calendars.Read`, `ChannelMessage.Read.All`.
7. Click **Grant admin consent** if you have admin rights on the tenant. If
   you don't (common at a university tenant like `captechu.edu`), ask IT —
   or just try signing in anyway: scopes a user is allowed to self-consent
   to will work, and the assistant will simply fail gracefully on tool calls
   that hit a scope it doesn't have (the error surfaces in the chat, not a
   crash).

No client secret is needed — a SPA app registration is a **public** client;
MSAL.js in the browser does the Authorization Code + PKCE flow, which
doesn't require one.

### 2. Configure the app

`backend/.env`:

```
GRAPH_MODE=delegated
```

(`AZURE_TENANT_ID` / `AZURE_CLIENT_ID` / `AZURE_CLIENT_SECRET` /
`GRAPH_USER_UPN` are only used by `app_only` mode — leave them blank.)

`frontend/.env.local`:

```
NEXT_PUBLIC_AZURE_CLIENT_ID=<the Application (client) ID from step 1>
NEXT_PUBLIC_AZURE_TENANT_ID=<the Directory (tenant) ID from step 1>
NEXT_PUBLIC_LOGIN_HINT=<the Microsoft account you're signing in with>
```

`NEXT_PUBLIC_LOGIN_HINT` just pre-fills the account on Microsoft's login
screen — the user still authenticates themselves there.

### 3. Restart both servers and sign in

Reload `http://localhost:3000`. The app checks `GRAPH_MODE` on load; in
`delegated` mode with no active session it shows a "Sign in with Microsoft"
screen instead of the chat. After signing in, every request carries the
signed-in user's Graph access token, and all four tool surfaces
(SharePoint/mail/calendar/Teams) operate against their real M365 data.

### Gotcha: bare `401`s on every single tool call

If sign-in succeeds — the chat loads, `/me` works — but every tool call
(SharePoint search, mail search, Teams search) comes back with a `401` that
has **no error body** (just "Client error '401 Unauthorized' for url ..."
with nothing explaining why), the tenant you signed into almost certainly
has **no Microsoft 365 workloads provisioned**: no Exchange Online mailbox,
no SharePoint Online, no Teams — just a bare Entra ID directory.

This happens easily by accident: the first time a personal or non-org
account (a Gmail-linked Microsoft account, for instance) touches the
Azure/Entra portal, Microsoft often auto-provisions an empty directory
tenant for it (something like `yournamegmail.onmicrosoft.com`), and the
account shows up inside it as an external/guest identity
(`you_gmail.com#EXT#@...`). That tenant is a real, working Entra ID
directory — which is why `/me` succeeds — but there's no mail/SharePoint/
Teams service behind it for anything else to authorize against. Graph's
failure mode for "no service here" is a blunt, bodyless `401`, which reads
identically to a scopes/consent problem but isn't one — no permission
change or admin consent grant fixes it, because there's no service to grant
access to.

Two ways to get real data instead:

- **Sign in with an account that's a native member of a real, licensed M365
  tenant** (e.g. a work or school account) rather than a personal account
  that ended up a guest in its own auto-created directory.
- **Use a [Microsoft 365 Developer Program](https://developer.microsoft.com/microsoft-365/dev-program)
  tenant.** Free, self-service, and built for exactly this: it hands you a
  sandbox tenant with licensed test users and pre-populated sample mail/
  SharePoint/Teams data — arguably a better fit for this demo than a real
  personal account either way.

## App-only (service-account) mode — no interactive login

For a backend-only integration acting as a single fixed mailbox (e.g. a
scheduled job), use `GRAPH_MODE=app_only` instead:

1. Same app registration flow as above, but grant **application** (not
   delegated) permissions instead, and create a **client secret**
   (Certificates & secrets) — admin consent is required for application
   permissions.
2. `backend/.env`: `GRAPH_MODE=app_only`, plus `AZURE_TENANT_ID`,
   `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`, and `GRAPH_USER_UPN` (the
   mailbox the app always acts as).
3. No frontend changes or sign-in screen — this mode never prompts anyone.

The Graph endpoint choices in `graph_http_base.py` are documented inline;
exact document-content extraction (`.docx`/`.xlsx`/`.pptx` → plain text) and
site/drive resolution are tenant-specific and are called out as the one spot
to verify against your actual tenant topology before relying on it.

## Design notes / known simplifications

- **Chat history is text-only across turns.** The frontend keeps the visible
  conversation (user/assistant text) and resends it each request; the Claude
  tool-use loop for a given turn is reconstructed fresh server-side rather
  than persisting `tool_use`/`tool_result` blocks across requests. This keeps
  the backend stateless (no session store) at the cost of Claude not
  remembering *which* tools it called on earlier turns — only what it said.
  A production version would persist the full block-level history per
  session.
- **Delegated tokens live in the browser only.** MSAL.js caches the token in
  `sessionStorage` and sends it to the backend per-request as a bearer
  token; the backend never stores it. Signing out (or closing the tab)
  clears it.
- **Read-only.** Tools only search and read; there's no write path (drafting
  email, creating events, posting to Teams). Deliberately out of scope to
  keep the security surface small for a demo — see `backend/app/tools.py` for
  where write tools would be added following the same pattern.
