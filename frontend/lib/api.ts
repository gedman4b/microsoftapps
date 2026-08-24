/**
 * Backend origin. An empty string means same-origin requests, which is how
 * production works on Vercel (`/api/*` is rewritten to the FastAPI service).
 *
 * Local `next dev` defaults to :8000 unless NEXT_PUBLIC_API_BASE_URL is set.
 */
export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL ??
  (process.env.NODE_ENV === "production" ? "" : "http://localhost:8000");
