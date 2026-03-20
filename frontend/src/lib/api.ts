const BACKEND_BASE_URL = "http://127.0.0.1:8000";

export type IndexResponse = {
  repo_path: string;
  count_files: number;
  count_chunks: number;
  count_indexed: number;
  collection_name: string;
};

export type SourceChunk = {
  score: number;
  relative_path: string;
  chunk_index: number;
  start_line: number;
  end_line: number;
  content: string;
};

export type AnswerResponse = {
  query: string;
  collection_name: string;
  answer: string;
  count_results: number;
  sources: SourceChunk[];
};

async function handleJsonResponse<T>(response: Response): Promise<T> {
  const payload = await response.json();
  if (!response.ok) {
    const detail = typeof payload?.detail === "string" ? payload.detail : "Request failed";
    throw new Error(toUserFriendlyError(detail));
  }
  return payload as T;
}

function toUserFriendlyError(detail: string): string {
  const normalized = detail.toLowerCase();

  if (normalized.includes("quota") || normalized.includes("429")) {
    return "Gemini API quota reached. Please wait for quota reset or check your billing plan.";
  }
  if (normalized.includes("gemini_api_key is not set")) {
    return "Gemini API key is missing. Please set GEMINI_API_KEY in backend .env.";
  }
  if (normalized.includes("qdrant_url is not set")) {
    return "Qdrant URL is missing. Please set QDRANT_URL in backend .env.";
  }
  if (normalized.includes("connection refused") || normalized.includes("qdrant")) {
    return "Could not connect to Qdrant. Please check that Qdrant is running and reachable.";
  }

  return detail;
}

export async function indexRepository(repoPath: string): Promise<IndexResponse> {
  const response = await fetch(`${BACKEND_BASE_URL}/api/index/repository`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      repo_path: repoPath,
      collection_name: "devgraph_chunks",
      chunk_size_lines: 40,
      overlap_lines: 5,
    }),
  });

  return handleJsonResponse<IndexResponse>(response);
}

export async function askQuestion(query: string): Promise<AnswerResponse> {
  const response = await fetch(`${BACKEND_BASE_URL}/api/query/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query,
      collection_name: "devgraph_chunks",
      limit: 5,
    }),
  });

  return handleJsonResponse<AnswerResponse>(response);
}
