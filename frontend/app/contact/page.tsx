export default function ContactPage() {
  return (
    <div className="flex h-screen items-center justify-center bg-surface">
      <div className="rounded-xl bg-white px-12 py-10 text-center shadow-lg">
        <h1 className="mb-3 text-sm font-medium uppercase tracking-wide text-slate-500">
          Email
        </h1>
        <a
          href="mailto:gedman4b@yahoo.com"
          className="text-2xl text-blue-600 hover:underline"
        >
          gedman4b@yahoo.com
        </a>
      </div>
    </div>
  );
}
