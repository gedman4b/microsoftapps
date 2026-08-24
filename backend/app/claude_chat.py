"""The Claude tool-use agentic loop.

Manual loop (not the SDK tool runner) because we need to stream text deltas
*and* emit our own tool_call/tool_result events to the frontend as they
happen — see shared/tool-use-concepts.md in the Claude API skill for why a
manual loop is the right call when you need control the runner doesn't
expose (per-token streaming interleaved with custom progress events).
"""

import json
import logging
from collections.abc import AsyncIterator
from typing import Any

import anthropic

from app.config import get_settings
from app.graph.base import GraphClient
from app.tools import TOOL_DEFINITIONS, dispatch_tool, summarize_result

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an internal AI assistant for Nova Retail Group employees, \
built to answer questions by looking things up across the company's Microsoft 365 \
environment: SharePoint document libraries, Outlook mail, the calendar, and Teams \
channel messages.

Use the available tools to find real information before answering — don't guess or \
make up figures, dates, or document contents. When you answer from a tool result, \
say where it came from (the document name and site, the email subject and sender, \
the event, or the Teams channel) so the user can verify it themselves.

If a search comes back empty or you can't find something, say so plainly rather than \
inventing an answer. Prefer a few well-targeted tool calls over many broad ones — if \
a first search doesn't have what's needed, refine the query rather than repeating it \
verbatim.

Keep answers focused and skip preamble like "I'll search for that" — just do it and \
report what you found."""

MAX_AGENT_TURNS = 8


def _client() -> anthropic.AsyncAnthropic:
    settings = get_settings()
    kwargs: dict[str, Any] = {}
    if settings.anthropic_api_key:
        kwargs["api_key"] = settings.anthropic_api_key
    return anthropic.AsyncAnthropic(**kwargs)


async def stream_chat(
    history: list[dict[str, Any]], graph: GraphClient
) -> AsyncIterator[dict[str, Any]]:
    """Run the agentic loop for one user turn, yielding ndjson-ready events:
    text_delta, tool_call, tool_result, done, error."""

    settings = get_settings()
    client = _client()
    messages: list[dict[str, Any]] = list(history)

    for _ in range(MAX_AGENT_TURNS):
        async with client.messages.stream(
            model=settings.claude_model,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOL_DEFINITIONS,
            output_config={"effort": "medium"},
            messages=messages,
        ) as stream:
            async for event in stream:
                if event.type == "content_block_delta" and event.delta.type == "text_delta":
                    yield {"type": "text_delta", "text": event.delta.text}
            response = await stream.get_final_message()

        if response.stop_reason == "refusal":
            yield {
                "type": "error",
                "message": "The assistant declined to respond to that request.",
            }
            return

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            yield {"type": "done"}
            return

        tool_use_blocks = [b for b in response.content if b.type == "tool_use"]
        tool_results: list[dict[str, Any]] = []

        for block in tool_use_blocks:
            yield {
                "type": "tool_call",
                "id": block.id,
                "name": block.name,
                "input": block.input,
            }
            try:
                result = await dispatch_tool(block.name, block.input, graph)
                is_error = False
            except Exception as exc:  # noqa: BLE001 - surface any tool failure to Claude
                # Claude only ever paraphrases this in its answer to the user
                # ("401 Unauthorized") rather than quoting it verbatim, so the
                # actual Graph error text (which usually explains *why* —
                # invalid audience, no license, consent not granted, etc.)
                # needs to land somewhere a human can see it directly.
                logger.warning(
                    "Tool %s failed with input %r: %s", block.name, block.input, exc
                )
                result = {"error": str(exc)}
                is_error = True

            yield {
                "type": "tool_result",
                "id": block.id,
                "name": block.name,
                "summary": summarize_result(block.name, result),
            }
            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                    "is_error": is_error,
                }
            )

        messages.append({"role": "user", "content": tool_results})

    yield {"type": "error", "message": "Stopped after too many tool-use turns."}
