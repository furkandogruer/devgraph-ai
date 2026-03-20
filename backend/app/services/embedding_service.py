"""
Embedding service.

Converts text chunks into numeric vectors using Gemini embeddings API.
"""

import os
from typing import List

import google.generativeai as genai


class EmbeddingService:
    """
    Small wrapper around Gemini embeddings.

    Keeps API-specific logic out of route handlers and orchestrators.
    """

    def __init__(self, model: str | None = None) -> None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or not api_key.strip():
            raise ValueError("GEMINI_API_KEY is not set")

        genai.configure(api_key=api_key)
        # Prefer text-embedding-004, allow override via env.
        requested_model = model or os.getenv("GEMINI_EMBEDDING_MODEL", "text-embedding-004")
        self.model = self._resolve_embedding_model(requested_model)

    def _resolve_embedding_model(self, requested_model: str) -> str:
        """
        Resolve a working Gemini embedding model name.

        Strategy:
        1) Try to discover models from Gemini and pick one that supports embedContent.
        2) Prefer requested_model if available.
        3) Fallback to first available embedding-capable model.
        4) If discovery fails, keep requested_model and let runtime fallback handle it.
        """
        try:
            models = list(genai.list_models())
        except Exception:
            return requested_model

        embedding_models = [
            m.name
            for m in models
            if any(method.endswith("embedContent") for method in (m.supported_generation_methods or []))
        ]
        if not embedding_models:
            return requested_model

        preferred_names = [requested_model, f"models/{requested_model}"]
        for preferred in preferred_names:
            if preferred in embedding_models:
                return preferred

        return embedding_models[0]

    def _embed_content(self, content: str, task_type: str) -> List[float]:
        """
        Call Gemini embedding API with a small fallback strategy for model naming.

        Some SDK/API-version combinations expect different model name formats.
        We keep this beginner-friendly by trying a short list in order.
        """
        # Try both "models/..." and bare model IDs because provider/sdk variants
        # may expect one or the other.
        bare_self_model = (
            self.model[len("models/") :] if self.model.startswith("models/") else self.model
        )
        candidate_models = [
            self.model,
            bare_self_model,
            f"models/{bare_self_model}",
            "gemini-embedding-001",
            "models/gemini-embedding-001",
        ]
        # Keep order, remove duplicates
        candidate_models = list(dict.fromkeys(candidate_models))

        last_error: Exception | None = None
        error_by_model: dict[str, str] = {}
        for candidate in candidate_models:
            # Try request styles with and without task_type.
            for use_task_type in (True, False):
                try:
                    kwargs = {"model": candidate, "content": content}
                    if use_task_type:
                        kwargs["task_type"] = task_type
                    response = genai.embed_content(**kwargs)
                    return list(response["embedding"])
                except Exception as exc:  # keep exact provider errors for final raise
                    last_error = exc
                    error_by_model[candidate] = str(exc)

        raise RuntimeError(
            f"Gemini embedding failed. Tried models: {candidate_models}. "
            f"Provider errors: {error_by_model}"
        ) from last_error

    def embed_text(self, text: str) -> List[float]:
        """
        Generate one embedding vector for a single text.
        """
        if not text.strip():
            raise ValueError("text must not be empty")

        return self._embed_content(content=text, task_type="retrieval_document")

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a batch of texts.
        Returns a list of vectors with the same order as input texts.
        """
        if not texts:
            return []

        return [self.embed_text(text) for text in texts]

    def embed_query(self, query: str) -> List[float]:
        """
        Generate one embedding vector for a natural language query.
        """
        if not query.strip():
            raise ValueError("query must not be empty")

        return self._embed_content(content=query, task_type="retrieval_query")

