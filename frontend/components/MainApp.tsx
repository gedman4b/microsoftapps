import Chat from "@/components/Chat";
import SourcesBar from "@/components/SourcesBar";

export default function MainApp({
  getToken,
  onSignOut,
}: {
  getToken: () => Promise<string | null>;
  onSignOut?: () => void;
}) {
  return (
    <div className="flex h-screen bg-surface">
      <SourcesBar getToken={getToken} onSignOut={onSignOut} />
      <main className="flex flex-1 flex-col">
        <Chat getToken={getToken} />
      </main>
    </div>
  );
}
