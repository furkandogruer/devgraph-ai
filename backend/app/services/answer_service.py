"""
Grounded answer generation service.

Flow:
1) Retrieve relevant chunks
2) Ask LLM to answer using only those chunks
3) Return answer + sources
"""

import os
from typing import Dict, List

import google.generativeai as genai

from app.services.retrieval_service import search_relevant_chunks


def _resolve_chat_model(requested_model: str) -> str:
    """
    Resolve a Gemini model that supports generateContent.
    """
    try:
        models = list(genai.list_models())
    except Exception:
        return requested_model

    generation_models = [
        m.name
        for m in models
        if any(method.endswith("generateContent") for method in (m.supported_generation_methods or []))
    ]
    if not generation_models:
        return requested_model

    preferred = [requested_model, f"models/{requested_model}"]
    for name in preferred:
        if name in generation_models:
            return name

    return generation_models[0]


def _build_grounded_prompt(query: str, sources: List[Dict[str, object]]) -> str:
    """
    Build a strict prompt that keeps the answer grounded in retrieved code.
    """
    context_blocks: List[str] = []
    for idx, src in enumerate(sources, start=1):
        context_blocks.append(
            "\n".join(
                [
                    f"[SOURCE {idx}]",
                    f"path: {src['relative_path']}",
                    f"chunk_index: {src['chunk_index']}",
                    f"lines: {src['start_line']}-{src['end_line']}",
                    f"score: {src['score']}",
                    "content:",
                    str(src["content"]),
                ]
            )
        )

    context_text = "\n\n".join(context_blocks) if context_blocks else "(no sources)"

    return f"""
You are a careful code assistant.

Answer the QUESTION using ONLY the provided SOURCES.
Rules:
- Do not invent files, functions, or behavior not present in SOURCES.
- If evidence is weak or missing, say clearly: "I don't have enough evidence in the retrieved code."
- Keep answer concise and beginner-friendly.
- When possible, cite file paths from sources in plain text.

QUESTION:
{query}

SOURCES:
{context_text}
""".strip()


def generate_grounded_answer(
    query: str,
    *,
    collection_name: str = "devgraph_chunks",
    limit: int = 5,
) -> Dict[str, object]:
    """
    Generate final answer grounded in retrieved chunks.
    """
    if not query.strip():
        raise ValueError("query must not be empty")
    if limit <= 0:
        raise ValueError("limit must be > 0")

    sources = search_relevant_chunks(
        query,
        collection_name=collection_name,
        limit=limit,
    )

    if not sources:
        return {
            "answer": "I don't have enough evidence in the retrieved code.",
            "sources": [],
        }

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        raise ValueError("GEMINI_API_KEY is not set")
    genai.configure(api_key=api_key)

    requested_model = os.getenv("GEMINI_CHAT_MODEL", "gemini-1.5-flash")
    model_name = _resolve_chat_model(requested_model)
    model = genai.GenerativeModel(model_name=model_name)

    prompt = _build_grounded_prompt(query, sources)
    response = model.generate_content(prompt)
    answer_text = (response.text or "").strip()
    if not answer_text:
        answer_text = "I don't have enough evidence in the retrieved code."

    return {
        "answer": answer_text,
        "sources": sources,
    }

