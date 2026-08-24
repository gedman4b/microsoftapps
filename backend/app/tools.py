"""Tool definitions Claude can call, and the dispatcher that executes them
against whichever GraphClient is active (mock or real).

Each tool description is deliberately specific about *when* to call it —
current Claude models trigger tools more reliably from prescriptive
descriptions than from generic ones (see the Claude API skill's tool-use
guidance).
"""

from typing import Any

from app.graph.base import GraphClient

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "search_sharepoint_documents",
        "description": (
            "Search SharePoint document libraries across the company by keyword. "
            "Call this when the user asks about a document, report, contract, "
            "policy, roadmap, or anything that would live in a SharePoint site "
            "rather than email or chat. Returns summaries with a snippet, not full "
            "text — follow up with read_document to get the full content of a "
            "specific result."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Keywords to search for in document name and content.",
                },
                "site": {
                    "type": "string",
                    "description": (
                        "Optional: restrict to one SharePoint site, e.g. 'Finance', "
                        "'Human Resources', 'Product & Engineering', 'Marketing'."
                    ),
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "read_document",
        "description": (
            "Fetch the full text content of a specific SharePoint document by its "
            "id. Call this after search_sharepoint_documents when you need more "
            "than the snippet to answer the question — e.g. to quote figures, "
            "terms, or dates from the document."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "document_id": {
                    "type": "string",
                    "description": "The id of the document, from a prior search_sharepoint_documents result.",
                }
            },
            "required": ["document_id"],
        },
    },
    {
        "name": "list_sharepoint_sites",
        "description": (
            "List all SharePoint sites in the tenant with their descriptions. "
            "Call this when the user asks what sites or teams have SharePoint "
            "spaces, or when you need to figure out which site to scope a search to."
        ),
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "search_emails",
        "description": (
            "Search the current user's Outlook mailbox by keyword. Call this when "
            "the user asks about an email, a message someone sent them, or wants "
            "to know what's in their inbox about a topic."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Keywords to search for in subject, sender, and body.",
                },
                "folder": {
                    "type": "string",
                    "description": "Optional folder name to restrict the search to.",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "read_email",
        "description": (
            "Fetch the full body of a specific email by id. Call this after "
            "search_emails when you need the complete message, not just the preview."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "email_id": {
                    "type": "string",
                    "description": "The id of the email, from a prior search_emails result.",
                }
            },
            "required": ["email_id"],
        },
    },
    {
        "name": "get_calendar_events",
        "description": (
            "Get the current user's calendar events in a date range, optionally "
            "filtered by keyword. Call this when the user asks about meetings, "
            "their schedule, or upcoming events. Dates are ISO 8601, e.g. "
            "'2026-08-01T00:00:00Z'. If the user doesn't give a range, use a "
            "reasonable default such as the next 14 days from today."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "start_date": {
                    "type": "string",
                    "description": "Start of the range, ISO 8601 datetime.",
                },
                "end_date": {
                    "type": "string",
                    "description": "End of the range, ISO 8601 datetime.",
                },
                "query": {
                    "type": "string",
                    "description": "Optional keyword to filter event subject/body.",
                },
            },
            "required": ["start_date", "end_date"],
        },
    },
    {
        "name": "search_teams_messages",
        "description": (
            "Search Microsoft Teams channel messages by keyword. Call this when "
            "the user asks what was discussed in Teams, in a specific channel, or "
            "wants to know if a topic came up in team chat."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Keywords to search for in message text.",
                },
                "channel": {
                    "type": "string",
                    "description": "Optional channel name to restrict the search to.",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_current_user_profile",
        "description": (
            "Get the signed-in user's display name, job title, department, and "
            "email. Call this when the user asks about their own profile, or when "
            "you need their identity/department to answer a question naturally "
            "(e.g. 'who am I signed in as')."
        ),
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
]


async def dispatch_tool(name: str, tool_input: dict[str, Any], graph: GraphClient) -> Any:
    """Execute a tool call against the active GraphClient and return
    JSON-serializable data for the tool_result content."""

    if name == "search_sharepoint_documents":
        results = await graph.search_documents(
            query=tool_input.get("query", ""), site=tool_input.get("site")
        )
        return [r.model_dump() for r in results]

    if name == "read_document":
        doc = await graph.get_document_content(tool_input["document_id"])
        if doc is None:
            return {"error": f"No document found with id {tool_input['document_id']!r}"}
        return doc.model_dump()

    if name == "list_sharepoint_sites":
        sites = await graph.list_sites()
        return [s.model_dump() for s in sites]

    if name == "search_emails":
        results = await graph.search_emails(
            query=tool_input.get("query", ""), folder=tool_input.get("folder")
        )
        return [r.model_dump() for r in results]

    if name == "read_email":
        mail = await graph.get_email(tool_input["email_id"])
        if mail is None:
            return {"error": f"No email found with id {tool_input['email_id']!r}"}
        return mail.model_dump()

    if name == "get_calendar_events":
        events = await graph.get_calendar_events(
            start_date=tool_input.get("start_date", ""),
            end_date=tool_input.get("end_date", ""),
            query=tool_input.get("query"),
        )
        return [e.model_dump() for e in events]

    if name == "search_teams_messages":
        results = await graph.search_teams_messages(
            query=tool_input.get("query", ""), channel=tool_input.get("channel")
        )
        return [r.model_dump() for r in results]

    if name == "get_current_user_profile":
        profile = await graph.get_user_profile()
        return profile.model_dump()

    return {"error": f"Unknown tool {name!r}"}


def summarize_result(name: str, result: Any) -> str:
    """Short human-readable activity line for the chat UI, e.g.
    'Found 3 documents' — never the raw payload."""

    if isinstance(result, dict) and "error" in result:
        return result["error"]
    if isinstance(result, list):
        count = len(result)
        noun = {
            "search_sharepoint_documents": "document",
            "search_emails": "email",
            "get_calendar_events": "event",
            "search_teams_messages": "message",
            "list_sharepoint_sites": "site",
        }.get(name, "result")
        return f"Found {count} {noun}{'s' if count != 1 else ''}"
    if name == "read_document":
        return f"Read {result.get('name', 'document')}"
    if name == "read_email":
        return f"Read email: {result.get('subject', '')}"
    if name == "get_current_user_profile":
        return f"Loaded profile for {result.get('display_name', 'user')}"
    return "Done"
