"""Mock implementation of GraphClient — realistic fixture data, no network calls.

This is what GRAPH_MODE=mock runs against. It implements the exact same
interface as RealGraphClient so the Claude tool layer is identical either way.
"""

from app.graph import fixtures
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


def _matches(query: str, *fields: str) -> bool:
    if not query:
        return True
    q = query.lower()
    return any(q in (field or "").lower() for field in fields)


class MockGraphClient:
    async def list_sites(self) -> list[SiteSummary]:
        return list(fixtures.SITES)

    async def search_documents(
        self, query: str, site: str | None = None
    ) -> list[DocumentSummary]:
        results = []
        for doc in fixtures.DOCUMENTS:
            if site and site.lower() not in doc.site.lower():
                continue
            if _matches(query, doc.name, doc.snippet, doc.content):
                results.append(
                    DocumentSummary(**doc.model_dump(exclude={"content"}))
                )
        return results

    async def get_document_content(self, document_id: str) -> DocumentContent | None:
        for doc in fixtures.DOCUMENTS:
            if doc.id == document_id:
                return doc
        return None

    async def search_emails(
        self, query: str, folder: str | None = None
    ) -> list[EmailSummary]:
        results = []
        for mail in fixtures.EMAILS:
            if _matches(query, mail.subject, mail.preview, mail.body, mail.sender):
                results.append(EmailSummary(**mail.model_dump(exclude={"to", "body"})))
        return results

    async def get_email(self, email_id: str) -> EmailContent | None:
        for mail in fixtures.EMAILS:
            if mail.id == email_id:
                return mail
        return None

    async def get_calendar_events(
        self, start_date: str, end_date: str, query: str | None = None
    ) -> list[CalendarEvent]:
        results = []
        for evt in fixtures.CALENDAR_EVENTS:
            if start_date and evt.start < start_date:
                continue
            if end_date and evt.start > end_date:
                continue
            if query and not _matches(query, evt.subject, evt.body):
                continue
            results.append(evt)
        return results

    async def search_teams_messages(
        self, query: str, channel: str | None = None
    ) -> list[TeamsMessage]:
        results = []
        for msg in fixtures.TEAMS_MESSAGES:
            if channel and channel.lower() not in msg.channel.lower():
                continue
            if _matches(query, msg.text, msg.channel, msg.team):
                results.append(msg)
        return results

    async def get_user_profile(self) -> UserProfile:
        return fixtures.USER_PROFILE
