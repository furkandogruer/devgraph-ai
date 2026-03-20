"""
Repository indexing service.

Orchestrates:
1) chunk preparation
2) embedding generation
3) Qdrant upsert
"""

from typing import Dict

from app.services.chunker import chunk_typescript_files
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStoreService


def index_repository(
    repo_path: str,
    *,
    collection_name: str = "devgraph_chunks",
    chunk_size_lines: int = 40,
    overlap_lines: int = 5,
) -> Dict[str, object]:
    """
    Index a repository into Qdrant.

    Returns summary counts for API response.
    """
    chunks = chunk_typescript_files(
        repo_path,
        chunk_size_lines=chunk_size_lines,
        overlap_lines=overlap_lines,
    )

    # Estimate file count from chunk metadata.
    count_files = len({c["relative_path"] for c in chunks})
    count_chunks = len(chunks)

    if count_chunks == 0:
        return {
            "count_files": count_files,
            "count_chunks": 0,
            "count_indexed": 0,
            "collection_name": collection_name,
        }

    texts = [str(chunk["content"]) for chunk in chunks]

    embedding_service = EmbeddingService()
    vectors = embedding_service.embed_texts(texts)

    vector_store = VectorStoreService()
    vector_size = len(vectors[0])
    vector_store.ensure_collection(collection_name, vector_size)
    count_indexed = vector_store.upsert_chunks(
        collection_name=collection_name,
        chunks=chunks,
        vectors=vectors,
    )

    return {
        "count_files": count_files,
        "count_chunks": count_chunks,
        "count_indexed": count_indexed,
        "collection_name": collection_name,
    }

