"use client";

import { FormEvent, useState } from "react";
import { askQuestion, AnswerResponse, indexRepository, IndexResponse } from "@/lib/api";

export default function HomePage() {
  const [repoPath, setRepoPath] = useState(
    "/Users/furkandogruer/Desktop/DevGraphAI/backend/test_repo",
  );
  const [query, setQuery] = useState("How is the App component defined?");

  const [isIndexing, setIsIndexing] = useState(false);
  const [isAsking, setIsAsking] = useState(false);

  const [indexResult, setIndexResult] = useState<IndexResponse | null>(null);
  const [answerResult, setAnswerResult] = useState<AnswerResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleIndex(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setIndexResult(null);
    setIsIndexing(true);
    try {
      const result = await indexRepository(repoPath);
      setIndexResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Indexing failed");
    } finally {
      setIsIndexing(false);
    }
  }

  async function handleAsk(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setAnswerResult(null);
    setIsAsking(true);
    try {
      const result = await askQuestion(query);
      setAnswerResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Question request failed");
    } finally {
      setIsAsking(false);
    }
  }

  return (
    <main className="mx-auto max-w-5xl px-4 py-10">
      <header className="mb-8">
        <h1 className="text-3xl font-bold">DevGraph AI</h1>
        <p className="mt-2 text-slate-600">
          Index a repository, ask a question, and view grounded code sources.
        </p>
      </header>

      <section className="mb-8 rounded-lg border bg-white p-5">
        <h2 className="text-xl font-semibold">1) Index Repository</h2>
        <form className="mt-4 flex flex-col gap-3" onSubmit={handleIndex}>
          <label className="text-sm font-medium">Repository path</label>
          <input
            value={repoPath}
            onChange={(e) => setRepoPath(e.target.value)}
            className="rounded-md border px-3 py-2"
            placeholder="/absolute/path/to/repo"
          />
          <button
            type="submit"
            disabled={isIndexing}
            className="w-fit rounded-md bg-slate-900 px-4 py-2 text-white disabled:opacity-60"
          >
            {isIndexing ? "Indexing..." : "Index Repository"}
          </button>
        </form>

        {indexResult && (
          <div className="mt-4 rounded-md bg-slate-100 p-3 text-sm">
            <p>
              <strong>Collection:</strong> {indexResult.collection_name}
            </p>
            <p>
              <strong>Files:</strong> {indexResult.count_files}
            </p>
            <p>
              <strong>Chunks:</strong> {indexResult.count_chunks}
            </p>
            <p>
              <strong>Indexed:</strong> {indexResult.count_indexed}
            </p>
          </div>
        )}
      </section>

      <section className="rounded-lg border bg-white p-5">
        <h2 className="text-xl font-semibold">2) Ask Question</h2>
        <form className="mt-4 flex flex-col gap-3" onSubmit={handleAsk}>
          <label className="text-sm font-medium">Question</label>
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="rounded-md border px-3 py-2"
            placeholder="Where is authentication implemented?"
          />
          <button
            type="submit"
            disabled={isAsking}
            className="w-fit rounded-md bg-blue-600 px-4 py-2 text-white disabled:opacity-60"
          >
            {isAsking ? "Asking..." : "Ask"}
          </button>
        </form>

        {error && <p className="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p>}

        {answerResult && (
          <div className="mt-6">
            <h3 className="text-lg font-semibold">Answer</h3>
            <p className="mt-2 whitespace-pre-wrap rounded-md bg-slate-100 p-3 text-sm">
              {answerResult.answer}
            </p>

            <h3 className="mt-6 text-lg font-semibold">
              Sources ({answerResult.count_results})
            </h3>
            <div className="mt-3 space-y-3">
              {answerResult.sources.map((source, index) => (
                <div key={`${source.relative_path}-${source.chunk_index}-${index}`} className="rounded-md border p-3">
                  <p className="text-sm">
                    <strong>{source.relative_path}</strong>
                  </p>
                  <p className="text-xs text-slate-600">
                    score: {source.score.toFixed(4)} | chunk: {source.chunk_index} | lines:{" "}
                    {source.start_line}-{source.end_line}
                  </p>
                  <pre className="mt-2 overflow-x-auto rounded bg-slate-50 p-2 text-xs">
                    {source.content}
                  </pre>
                </div>
              ))}
            </div>
          </div>
        )}
      </section>
    </main>
  );
}
