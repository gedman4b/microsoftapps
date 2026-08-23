import type { ChatMessage, SourcesResponse, StreamEvent } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

function authHeaders(token: string | null): Record<string, string> {
  return token ? { Authorization: `Bearer ${token}` } : {};
}

/**
 * Streams a chat turn from the backend. The backend responds with
 * newline-delimited JSON (ndjson) rather than SSE so we can POST the full
 * message history in the request body with no separate connection setup.
 *
 * `token` is the Graph access token from MSAL when running in delegated
 * (real Microsoft sign-in) mode; pass null for mock/app_only mode.
 */
export async function streamChat(
  messages: ChatMessage[],
  token: string | null,
  onEvent: (event: StreamEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeaders(token) },
    body: JSON.stringify({
      messages: messages.map((m) => ({ role: m.role, content: m.content })),
    }),
    signal,
  });

  if (res.status === 401) {
    onEvent({ type: "error", message: "Your Microsoft sign-in expired — please sign in again." });
    return;
  }

  if (!res.ok || !res.body) {
    onEvent({ type: "error", message: `Request failed (${res.status})` });
    return;
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    let newlineIndex = buffer.indexOf("\n");
    while (newlineIndex !== -1) {
      const line = buffer.slice(0, newlineIndex).trim();
      buffer = buffer.slice(newlineIndex + 1);
      if (line) {
        try {
          onEvent(JSON.parse(line) as StreamEvent);
        } catch {
          // ignore a malformed line rather than breaking the whole stream
        }
      }
      newlineIndex = buffer.indexOf("\n");
    }
  }
}

export async function fetchSources(token: string | null): Promise<SourcesResponse> {
  const res = await fetch(`${API_BASE}/api/sources`, {
    headers: authHeaders(token),
  });
  if (!res.ok) {
    throw new Error("Failed to load connected sources");
  }
  return res.json();
}
