"use client";

import { useEffect, useRef, useState } from "react";
import { streamChat } from "@/lib/streamChat";
import type { ChatMessage, ToolActivityItem } from "@/lib/types";
import MessageBubble from "./MessageBubble";

const SUGGESTIONS = [
  "What's in the Q3 budget review, and why did marketing go over?",
  "Summarize the Meridian Logistics renewal terms and when we need to decide.",
  "What do I need to do before the September new hire cohort starts?",
  "Is anything blocking the H2 product roadmap?",
];

function newId(): string {
  return Math.random().toString(36).slice(2);
}

export default function Chat({
  getToken,
}: {
  getToken: () => Promise<string | null>;
}) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function send(text: string) {
    const trimmed = text.trim();
    if (!trimmed || isStreaming) return;

    const userMessage: ChatMessage = { id: newId(), role: "user", content: trimmed };
    const assistantId = newId();
    const historyForRequest = [...messages, userMessage];

    setMessages([
      ...historyForRequest,
      { id: assistantId, role: "assistant", content: "", tools: [] },
    ]);
    setInput("");
    setIsStreaming(true);

    const toolsById = new Map<string, ToolActivityItem>();

    try {
      const token = await getToken();
      await streamChat(historyForRequest, token, (event) => {
        setMessages((prev) =>
          prev.map((m) => {
            if (m.id !== assistantId) return m;

            switch (event.type) {
              case "text_delta":
                return { ...m, content: m.content + event.text };
              case "tool_call":
                toolsById.set(event.id, {
                  id: event.id,
                  name: event.name,
                  input: event.input,
                  status: "running",
                });
                return { ...m, tools: Array.from(toolsById.values()) };
              case "tool_result": {
                const existing = toolsById.get(event.id);
                if (existing) {
                  toolsById.set(event.id, {
                    ...existing,
                    status: "done",
                    summary: event.summary,
                  });
                }
                return { ...m, tools: Array.from(toolsById.values()) };
              }
              case "error":
                return { ...m, error: event.message };
              default:
                return m;
            }
          }),
        );
      });
    } catch {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId
            ? { ...m, error: "Lost connection to the backend mid-response." }
            : m,
        ),
      );
    } finally {
      setIsStreaming(false);
    }
  }

  return (
    <div className="flex h-full flex-1 flex-col">
      <div className="flex-1 overflow-y-auto px-6 py-6">
        <div className="mx-auto flex max-w-3xl flex-col gap-4">
          {messages.length === 0 && (
            <div className="mt-10">
              <p className="mb-4 text-sm text-slate-500">
                Try a question that spans SharePoint, mail, calendar, and Teams:
              </p>
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    onClick={() => send(s)}
                    className="rounded-lg border border-border bg-panel px-3 py-2.5 text-left text-sm text-slate-600 transition hover:border-indigo-400 hover:text-slate-900"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          )}
          {messages.map((m) => (
            <MessageBubble key={m.id} message={m} />
          ))}
          <div ref={bottomRef} />
        </div>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          send(input);
        }}
        className="border-t border-border bg-surface px-6 py-4"
      >
        <div className="mx-auto flex max-w-3xl items-end gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                send(input);
              }
            }}
            placeholder="Ask about a document, contract, meeting, or message..."
            rows={1}
            className="max-h-40 flex-1 resize-none rounded-lg border border-border bg-panel px-3 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-400 focus:outline-none"
          />
          <button
            type="submit"
            disabled={isStreaming || !input.trim()}
            className="rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-40"
          >
            {isStreaming ? "..." : "Send"}
          </button>
        </div>
      </form>
    </div>
  );
}
