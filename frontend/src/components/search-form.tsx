"use client";

import { useState, type SubmitEvent } from "react";

// Mirrors the result shape of search_experiences in src/services/retrieval.py.
type SearchResult = {
  id: number;
  company_id: number;
  project_title: string;
  content: string;
  similarity: number;
};

export default function SearchForm() {
  const [searching, setSearching] = useState(false);
  const [results, setResults] = useState<SearchResult[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const query = String(data.get("query") ?? "").trim();
    if (!query) return;

    setSearching(true);
    setResults(null);
    setError(null);

    try {
      const response = await fetch(
        `/api/search?${new URLSearchParams({ query })}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ query }),
        },
      );

      if (!response.ok) {
        throw new Error(`Request failed with status ${response.status}`);
      }

      setResults(await response.json());
    } catch (error) {
      setError(error instanceof Error ? error.message : "Something went wrong");
    } finally {
      setSearching(false);
    }
  }

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="space-y-5">
        <label className="block text-sm font-medium">
          Search query
          <textarea
            name="query"
            required
            rows={8}
            placeholder="Paste a job description or describe the experience you're looking for"
            className="mt-1 block w-full rounded-md border border-foreground/20 bg-transparent px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30"
          />
        </label>

        <button
          type="submit"
          disabled={searching}
          className="rounded-md bg-indigo-600 px-5 py-2 text-sm font-medium text-white hover:bg-indigo-500 disabled:opacity-50"
        >
          {searching ? "Searching…" : "Search"}
        </button>
      </form>

      {error && (
        <p role="alert" className="text-sm text-red-600">
          {error}
        </p>
      )}

      {results?.length === 0 && (
        <p role="status" className="text-sm text-foreground/60">
          No matching experience found.
        </p>
      )}

      {results && results.length > 0 && (
        <ul className="space-y-3">
          {results.map((result) => (
            <li
              key={result.id}
              className="rounded-md border border-foreground/15 p-4"
            >
              <div className="flex justify-between gap-4">
                <h2 className="text-sm font-semibold">
                  {result.project_title}
                </h2>
                <span className="shrink-0 text-xs text-foreground/60">
                  Similarity {result.similarity.toFixed(3)}
                </span>
              </div>
              <p className="mt-2 whitespace-pre-wrap text-sm">
                {result.content}
              </p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
