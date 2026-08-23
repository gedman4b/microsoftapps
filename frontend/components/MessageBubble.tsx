import type { ChatMessage } from "@/lib/types";
import ToolActivity from "./ToolActivity";

export default function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div className={`max-w-[75%] ${isUser ? "items-end" : "items-start"} flex flex-col`}>
        {!isUser && message.tools && message.tools.length > 0 && (
          <ToolActivity items={message.tools} />
        )}
        {message.content && (
          <div
            className={`whitespace-pre-wrap rounded-2xl px-4 py-2.5 text-[15px] leading-relaxed ${
              isUser
                ? "rounded-br-sm bg-indigo-600 text-white"
                : "rounded-bl-sm border border-border bg-panel text-slate-900"
            }`}
          >
            {message.content}
          </div>
        )}
        {message.error && (
          <div className="rounded-2xl border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700">
            {message.error}
          </div>
        )}
      </div>
    </div>
  );
}
