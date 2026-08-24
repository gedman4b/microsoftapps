import json
from collections.abc import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

from app.claude_chat import stream_chat
from app.config import get_settings
from app.graph.exceptions import DelegatedAuthRequiredError
from app.graph.factory import get_graph_client
from app.models import ChatRequest

app = FastAPI(title="M365 Claude Assistant API")

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.frontend_origin.split(",") if origin.strip()],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_methods=["*"],
    allow_headers=["*"],
)


def _bearer_token(request: Request) -> str | None:
    """Pull the Graph access token the frontend attached to this request.

    Only present (and only required) in GRAPH_MODE=delegated — that's the
    token MSAL.js obtained when the user signed in with Microsoft. mock and
    app_only requests won't send one, and don't need to.
    """
    header = request.headers.get("authorization")
    if header and header.lower().startswith("bearer "):
        return header[7:].strip()
    return None


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "graph_mode": settings.graph_mode}


@app.get("/api/sources")
async def sources(request: Request) -> dict:
    """Connection status for the sidebar. In delegated mode this doubles as
    the "am I signed in" check the frontend uses to decide whether to show
    the Microsoft sign-in screen."""
    token = _bearer_token(request)
    try:
        graph = get_graph_client(token)
        profile = await graph.get_user_profile()
    except DelegatedAuthRequiredError:
        return {"graph_mode": settings.graph_mode, "authenticated": False}
    except Exception as exc:  # noqa: BLE001 - surface Graph/token errors to the UI
        return {
            "graph_mode": settings.graph_mode,
            "authenticated": False,
            "error": str(exc),
        }

    return {
        "graph_mode": settings.graph_mode,
        "authenticated": True,
        "signed_in_as": profile.model_dump(),
        "connectors": [
            {"name": "SharePoint", "status": "connected"},
            {"name": "Outlook Mail", "status": "connected"},
            {"name": "Calendar", "status": "connected"},
            {"name": "Teams", "status": "connected"},
        ],
    }


@app.post("/api/chat")
async def chat(request: Request, chat_request: ChatRequest):
    token = _bearer_token(request)
    try:
        graph = get_graph_client(token)
    except DelegatedAuthRequiredError:
        return JSONResponse(
            status_code=401,
            content={"error": "Sign in with Microsoft required for this request."},
        )

    history = [{"role": m.role, "content": m.content} for m in chat_request.messages]

    async def event_stream() -> AsyncIterator[bytes]:
        try:
            async for event in stream_chat(history, graph):
                yield (json.dumps(event) + "\n").encode("utf-8")
        except Exception as exc:  # noqa: BLE001 - report failure to the client, don't 500 mid-stream
            yield (json.dumps({"type": "error", "message": str(exc)}) + "\n").encode(
                "utf-8"
            )

    return StreamingResponse(event_stream(), media_type="application/x-ndjson")
