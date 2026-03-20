"""
Semantic retrieval service.

This milestone only performs:
query embedding -> vector search -> return matched chunks.
"""

from typing import Dict, List

from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStoreService


def search_relevant_chunks(
    query: str,
    *,
    collection_name: str = "devgraph_chunks",
    limit: int = 5,
) -> List[Dict[str, object]]:
    """
    Search indexed chunks in Qdrant using semantic similarity.
    """
    if not query.strip():
        raise ValueError("query must not be empty")
    if limit <= 0:
        raise ValueError("limit must be > 0")

    embedding_service = EmbeddingService()
    query_vector = embedding_service.embed_query(query)

    vector_store = VectorStoreService()
    return vector_store.search_similar_chunks(
        collection_name=collection_name,
        query_vector=query_vector,
        limit=limit,
    )

