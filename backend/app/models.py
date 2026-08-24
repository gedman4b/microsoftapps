from typing import Literal

from pydantic import BaseModel


# ---- M365 / Graph domain models -------------------------------------------------


class DocumentSummary(BaseModel):
    id: str
    name: str
    site: str
    library: str
    last_modified: str
    modified_by: str
    web_url: str
    snippet: str


class DocumentContent(DocumentSummary):
    content: str


class SiteSummary(BaseModel):
    id: str
    name: str
    description: str
    web_url: str


class EmailSummary(BaseModel):
    id: str
    subject: str
    sender: str
    received: str
    preview: str


class EmailContent(EmailSummary):
    to: list[str]
    body: str


class CalendarEvent(BaseModel):
    id: str
    subject: str
    start: str
    end: str
    organizer: str
    attendees: list[str]
    location: str
    body: str


class TeamsMessage(BaseModel):
    id: str
    channel: str
    team: str
    sender: str
    posted: str
    text: str


class UserProfile(BaseModel):
    display_name: str
    job_title: str
    department: str
    email: str


# ---- Chat API ---------------------------------------------------------------


class ChatMessageIn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessageIn]
