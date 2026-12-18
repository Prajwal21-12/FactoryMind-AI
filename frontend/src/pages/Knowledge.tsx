
import { useEffect, useState } from "react";
import { api } from "../services/api";
import { Panel } from "../components/Panel";

type KnowledgeDocument = {
  id: string;
  title: string;
  content: string;
};

type KnowledgeResult = {
  id: string;
  title: string;
  snippet?: string;
  content?: string;
  score?: number;
};

type KnowledgeItem = {
  id: string;
  title: string;
  snippet?: string;
  content?: string;
  score?: number;
};

type MemoryItem = {
  agent: string;
  kind: string;
  content: string;
  created_at: string;
};

export function Knowledge() {
  const [docs, setDocs] = useState<KnowledgeDocument[]>([]);
  const [query, setQuery] = useState("bearing vibration maintenance");
  const [results, setResults] = useState<KnowledgeResult[]>([]);
  const [memory, setMemory] = useState<MemoryItem[]>([]);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api<KnowledgeDocument[]>("/knowledge")
      .then(setDocs)
      .catch(() => {
        setError("Unable to load maintenance knowledge documents.");
      });

    api<MemoryItem[]>("/memory")
      .then(setMemory)
      .catch(() => {});
  }, []);

  async function search() {
    if (!query.trim()) return;

    setSearching(true);
    setError("");

    try {
      const response = await api<KnowledgeResult[]>(
        `/knowledge?q=${encodeURIComponent(query)}`
      );

      setResults(response);
    } catch {
      setError("Knowledge search failed. Please try again.");
    } finally {
      setSearching(false);
    }
  }

  const displayedItems: KnowledgeItem[] = results.length
    ? results
    : docs.map((doc) => ({
        id: doc.id,
        title: doc.title,
        content: doc.content,
      }));

  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <Panel title="MAINTENANCE KNOWLEDGE BASE">
        <div className="flex gap-2">
          <input
            className="industrial-input min-w-0 flex-1"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                void search();
              }
            }}
            placeholder="Search maintenance knowledge..."
          />

          <button
            className="industrial-button text-xs"
            onClick={() => void search()}
            disabled={searching}
          >
            {searching ? "Searching..." : "Search"}
          </button>
        </div>

        {error && (
          <p className="mt-3 text-xs text-red-400">{error}</p>
        )}

        <div className="mt-3 space-y-2">
          {displayedItems.length ? (
            displayedItems.map((d) => (
              <article
                key={d.id}
                className="rounded-lg border border-industrial-border p-3"
              >
                <b className="text-sm">{d.title}</b>

                <p className="mt-1 text-xs leading-5 text-industrial-muted">
                  {d.snippet || d.content?.slice(0, 300) || "No content available."}
                </p>

                <span className="text-[10px] text-industrial-green">
                  {d.id}
                  {d.score !== undefined ? ` · score ${d.score}` : ""}
                </span>
              </article>
            ))
          ) : (
            <p className="text-sm text-industrial-muted">
              No maintenance documents available.
            </p>
          )}
        </div>
      </Panel>

      <Panel title="PERSISTENT AGENT MEMORY">
        <div className="max-h-[600px] space-y-2 overflow-auto">
          {memory.length ? (
            memory.map((m, i) => (
              <div
                key={`${m.agent}-${m.created_at}-${i}`}
                className="rounded-lg border border-industrial-border p-3"
              >
                <div className="flex justify-between text-xs">
                  <b>{m.agent}</b>
                  <span className="text-industrial-green">{m.kind}</span>
                </div>

                <p className="mt-2 text-xs text-industrial-muted">
                  {m.content}
                </p>
              </div>
            ))
          ) : (
            <p className="text-sm text-industrial-muted">
              Memory will appear as agents process events.
            </p>
          )}
        </div>
      </Panel>
    </div>
  );
}
