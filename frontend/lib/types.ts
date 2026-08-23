export type ChatRole = "user" | "assistant";

export interface ChatMessage {
  id: string;
  role: ChatRole;
  content: string;
  tools?: ToolActivityItem[];
  error?: string;
}

export interface ToolActivityItem {
  id: string;
  name: string;
  input: Record<string, unknown>;
  status: "running" | "done";
  summary?: string;
}

export type StreamEvent =
  | { type: "text_delta"; text: string }
  | { type: "tool_call"; id: string; name: string; input: Record<string, unknown> }
  | { type: "tool_result"; id: string; name: string; summary: string }
  | { type: "done" }
  | { type: "error"; message: string };

export type GraphMode = "mock" | "app_only" | "delegated";

export interface SourcesResponse {
  graph_mode: GraphMode;
  authenticated: boolean;
  signed_in_as?: {
    display_name: string;
    job_title: string;
    department: string;
    email: string;
  };
  connectors?: { name: string; status: string }[];
  error?: string;
}

export const TOOL_LABELS: Record<string, string> = {
  search_sharepoint_documents: "Searching SharePoint",
  read_document: "Reading document",
  list_sharepoint_sites: "Listing SharePoint sites",
  search_emails: "Searching mail",
  read_email: "Reading email",
  get_calendar_events: "Checking calendar",
  search_teams_messages: "Searching Teams",
  get_current_user_profile: "Loading profile",
};
