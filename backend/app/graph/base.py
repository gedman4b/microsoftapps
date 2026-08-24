"""Abstract Microsoft Graph client interface.

Every M365 integration (SharePoint, Outlook mail, Calendar, Teams) that Claude
can call as a tool goes through this interface. `MockGraphClient` implements it
against realistic in-memory fixtures so the whole app runs with no Azure
tenant. `RealGraphClient` implements the same interface against the live
Microsoft Graph API. The rest of the app (tools.py, claude_chat.py) never
knows which one it's talking to — swapping is a config change (GRAPH_MODE),
not a code change.
"""

from typing import Protocol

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


class GraphClient(Protocol):
    async def list_sites(self) -> list[SiteSummary]: ...

    async def search_documents(
        self, query: str, site: str | None = None
    ) -> list[DocumentSummary]: ...

    async def get_document_content(self, document_id: str) -> DocumentContent | None: ...

    async def search_emails(
        self, query: str, folder: str | None = None
    ) -> list[EmailSummary]: ...

    async def get_email(self, email_id: str) -> EmailContent | None: ...

    async def get_calendar_events(
        self, start_date: str, end_date: str, query: str | None = None
    ) -> list[CalendarEvent]: ...

    async def search_teams_messages(
        self, query: str, channel: str | None = None
    ) -> list[TeamsMessage]: ...

    async def get_user_profile(self) -> UserProfile: ...
