"""Shared Graph v1.0 HTTP calls used by both auth strategies.

AppOnlyGraphClient (service-account, client-credentials) and
DelegatedGraphClient (signed-in user, token issued to their own session) hit
the exact same Graph endpoints and shape the same response data — the only
real difference is *how* the bearer token is obtained and *whose* mailbox
"/me" resolves to. That difference is isolated to `_access_token()` and the
`user_segment` each subclass passes in ("me" for delegated, "users/{upn}"
for app-only); everything else lives here once.
"""

from abc import ABC, abstractmethod

import httpx

from app.models import (
    CalendarEvent,
    DocumentContent,
    DocumentSummary,
    EmailContent,
    EmailSummary,
    SiteSummary,
    TeamsMessage,
    UserProfile,
)

GRAPH_BASE = "https://graph.microsoft.com/v1.0"


def _graph_error_message(exc: httpx.HTTPStatusError) -> str:
    try:
        body = exc.response.json()
        return body.get("error", {}).get("message", str(exc))
    except Exception:  # noqa: BLE001 - fall back to the raw exception text
        return str(exc)


class BaseHttpGraphClient(ABC):
    def __init__(self, user_segment: str):
        # "me" for delegated auth, or "users/{upn}" for app-only auth.
        self._user_segment = user_segment

    @abstractmethod
    async def _access_token(self) -> str: ...

    async def _client(self) -> httpx.AsyncClient:
        token = await self._access_token()
        return httpx.AsyncClient(
            base_url=GRAPH_BASE,
            headers={"Authorization": f"Bearer {token}"},
            timeout=20.0,
        )

    async def list_sites(self) -> list[SiteSummary]:
        async with await self._client() as client:
            try:
                resp = await client.get("/sites", params={"search": "*"})
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise RuntimeError(_graph_error_message(exc)) from exc
            data = resp.json().get("value", [])
        return [
            SiteSummary(
                id=s["id"],
                name=s.get("displayName", s.get("name", "")),
                description=s.get("description") or "",
                web_url=s.get("webUrl", ""),
            )
            for s in data
        ]

    async def search_documents(
        self, query: str, site: str | None = None
    ) -> list[DocumentSummary]:
        # Microsoft Search API — cross-site content search, the modern
        # replacement for per-site drive listing + filtering.
        async with await self._client() as client:
            try:
                resp = await client.post(
                    "/search/query",
                    json={
                        "requests": [
                            {
                                "entityTypes": ["driveItem"],
                                "query": {"queryString": query or "*"},
                                "from": 0,
                                "size": 15,
                            }
                        ]
                    },
                )
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise RuntimeError(_graph_error_message(exc)) from exc
            hits = (
                resp.json()
                .get("value", [{}])[0]
                .get("hitsContainers", [{}])[0]
                .get("hits", [])
            )
        results = []
        for hit in hits:
            res = hit.get("resource", {})
            parent = res.get("parentReference", {})
            results.append(
                DocumentSummary(
                    id=res.get("id", ""),
                    name=res.get("name", ""),
                    site=parent.get("siteId", ""),
                    library=parent.get("driveId", ""),
                    last_modified=res.get("lastModifiedDateTime", ""),
                    modified_by=res.get("lastModifiedBy", {})
                    .get("user", {})
                    .get("displayName", ""),
                    web_url=res.get("webUrl", ""),
                    snippet=hit.get("summary", ""),
                )
            )
        return results

    async def get_document_content(self, document_id: str) -> DocumentContent | None:
        # document_id here is expected to be a Graph driveItem id resolved
        # from a prior search_documents call. Downloading arbitrary Office
        # formats (.docx/.xlsx/.pptx) as plain text typically requires an
        # export step (e.g. Graph's preview/convert endpoints) — plug in
        # your tenant's preferred text-extraction path here.
        async with await self._client() as client:
            meta = await client.get(f"/drive/items/{document_id}")
            if meta.status_code == 404:
                return None
            try:
                meta.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise RuntimeError(_graph_error_message(exc)) from exc
            m = meta.json()
            content_resp = await client.get(f"/drive/items/{document_id}/content")
            text = content_resp.text if content_resp.status_code == 200 else ""
        return DocumentContent(
            id=m.get("id", document_id),
            name=m.get("name", ""),
            site=m.get("parentReference", {}).get("siteId", ""),
            library=m.get("parentReference", {}).get("driveId", ""),
            last_modified=m.get("lastModifiedDateTime", ""),
            modified_by=m.get("lastModifiedBy", {}).get("user", {}).get("displayName", ""),
            web_url=m.get("webUrl", ""),
            snippet=text[:200],
            content=text,
        )

    async def search_emails(
        self, query: str, folder: str | None = None
    ) -> list[EmailSummary]:
        path = f"/{self._user_segment}/messages"
        params: dict[str, str] = {"$top": "15"}
        if query:
            params["$search"] = f'"{query}"'
        async with await self._client() as client:
            try:
                resp = await client.get(path, params=params)
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise RuntimeError(_graph_error_message(exc)) from exc
            data = resp.json().get("value", [])
        return [
            EmailSummary(
                id=m["id"],
                subject=m.get("subject", ""),
                sender=m.get("from", {}).get("emailAddress", {}).get("address", ""),
                received=m.get("receivedDateTime", ""),
                preview=m.get("bodyPreview", ""),
            )
            for m in data
        ]

    async def get_email(self, email_id: str) -> EmailContent | None:
        async with await self._client() as client:
            resp = await client.get(f"/{self._user_segment}/messages/{email_id}")
            if resp.status_code == 404:
                return None
            try:
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise RuntimeError(_graph_error_message(exc)) from exc
            m = resp.json()
        return EmailContent(
            id=m["id"],
            subject=m.get("subject", ""),
            sender=m.get("from", {}).get("emailAddress", {}).get("address", ""),
            received=m.get("receivedDateTime", ""),
            preview=m.get("bodyPreview", ""),
            to=[
                r.get("emailAddress", {}).get("address", "")
                for r in m.get("toRecipients", [])
            ],
            body=m.get("body", {}).get("content", ""),
        )

    async def get_calendar_events(
        self, start_date: str, end_date: str, query: str | None = None
    ) -> list[CalendarEvent]:
        async with await self._client() as client:
            try:
                resp = await client.get(
                    f"/{self._user_segment}/calendarView",
                    params={
                        "startDateTime": start_date,
                        "endDateTime": end_date,
                        "$top": "25",
                    },
                )
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise RuntimeError(_graph_error_message(exc)) from exc
            data = resp.json().get("value", [])
        events = [
            CalendarEvent(
                id=e["id"],
                subject=e.get("subject", ""),
                start=e.get("start", {}).get("dateTime", ""),
                end=e.get("end", {}).get("dateTime", ""),
                organizer=e.get("organizer", {})
                .get("emailAddress", {})
                .get("name", ""),
                attendees=[
                    a.get("emailAddress", {}).get("name", "")
                    for a in e.get("attendees", [])
                ],
                location=e.get("location", {}).get("displayName", ""),
                body=e.get("bodyPreview", ""),
            )
            for e in data
        ]
        if query:
            q = query.lower()
            events = [e for e in events if q in e.subject.lower() or q in e.body.lower()]
        return events

    async def search_teams_messages(
        self, query: str, channel: str | None = None
    ) -> list[TeamsMessage]:
        # Microsoft Search API again — searching chat/channel messages
        # requires ChannelMessage.Read.All (app) or Channel/ChatMessage
        # read permissions (delegated) with admin consent.
        async with await self._client() as client:
            try:
                resp = await client.post(
                    "/search/query",
                    json={
                        "requests": [
                            {
                                "entityTypes": ["chatMessage"],
                                "query": {"queryString": query or "*"},
                                "from": 0,
                                "size": 15,
                            }
                        ]
                    },
                )
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise RuntimeError(_graph_error_message(exc)) from exc
            hits = (
                resp.json()
                .get("value", [{}])[0]
                .get("hitsContainers", [{}])[0]
                .get("hits", [])
            )
        results = []
        for hit in hits:
            res = hit.get("resource", {})
            results.append(
                TeamsMessage(
                    id=res.get("id", ""),
                    channel=res.get("channelIdentity", {}).get("channelId", ""),
                    team=res.get("channelIdentity", {}).get("teamId", ""),
                    sender=res.get("from", {})
                    .get("user", {})
                    .get("displayName", ""),
                    posted=res.get("createdDateTime", ""),
                    text=res.get("body", {}).get("content", ""),
                )
            )
        if channel:
            c = channel.lower()
            results = [r for r in results if c in r.channel.lower()]
        return results

    async def get_user_profile(self) -> UserProfile:
        async with await self._client() as client:
            try:
                resp = await client.get(f"/{self._user_segment}")
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise RuntimeError(_graph_error_message(exc)) from exc
            u = resp.json()
        return UserProfile(
            display_name=u.get("displayName", ""),
            job_title=u.get("jobTitle", "") or "",
            department=u.get("department", "") or "",
            email=u.get("mail", "") or u.get("userPrincipalName", ""),
        )
