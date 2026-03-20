"""
Qdrant vector storage service.

Responsible for collection setup and saving chunk vectors with metadata.
"""

import os
from typing import Dict, List

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, ScoredPoint, VectorParams


class VectorStoreService:
    """Simple service for writing vectors into Qdrant."""

    def __init__(self) -> None:
        qdrant_url = os.getenv("QDRANT_URL")
        if not qdrant_url:
            raise ValueError("QDRANT_URL is not set")

        qdrant_api_key = os.getenv("QDRANT_API_KEY")
        self.client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)

    def ensure_collection(self, collection_name: str, vector_size: int) -> None:
        """
        Create collection if it does not exist yet.
        If already present, keep it as is.
        """
        existing = [c.name for c in self.client.get_collections().collections]
        if collection_name in existing:
            return

        self.client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )

    def upsert_chunks(
        self,
        *,
        collection_name: str,
        chunks: List[Dict[str, object]],
        vectors: List[List[float]],
    ) -> int:
        """
        Save chunk vectors and metadata in Qdrant.

        Returns number of indexed points.
        """
        if len(chunks) != len(vectors):
            raise ValueError("chunks and vectors must have the same length")
        if not chunks:
            return 0

        points: List[PointStruct] = []
        for i, (chunk, vector) in enumerate(zip(chunks, vectors)):
            # Stable ID based on path + chunk_index keeps this beginner-friendly.
            path = str(chunk["relative_path"])
            chunk_index = int(chunk["chunk_index"])
            point_id = abs(hash(f"{path}:{chunk_index}"))

            payload = {
                "relative_path": path,
                "chunk_index": chunk_index,
                "start_line": int(chunk["start_line"]),
                "end_line": int(chunk["end_line"]),
                "content": str(chunk["content"]),
            }
            points.append(PointStruct(id=point_id, vector=vector, payload=payload))

        self.client.upsert(collection_name=collection_name, points=points)
        return len(points)

    def search_similar_chunks(
        self,
        *,
        collection_name: str,
        query_vector: List[float],
        limit: int = 5,
    ) -> List[Dict[str, object]]:
        """
        Search Qdrant for chunks similar to a query vector.

        Returns a list of result dictionaries with score and stored payload metadata.
        """
        if limit <= 0:
            raise ValueError("limit must be > 0")
        if not query_vector:
            raise ValueError("query_vector must not be empty")

        # qdrant-client API changed over versions:
        # - newer versions use query_points(...)
        # - older versions use search(...)
        if hasattr(self.client, "query_points"):
            query_response = self.client.query_points(
                collection_name=collection_name,
                query=query_vector,
                limit=limit,
                with_payload=True,
                with_vectors=False,
            )
            points: List[ScoredPoint] = list(query_response.points)
        else:
            points = self.client.search(
                collection_name=collection_name,
                query_vector=query_vector,
                limit=limit,
                with_payload=True,
                with_vectors=False,
            )

        results: List[Dict[str, object]] = []
        for point in points:
            payload = point.payload or {}
            results.append(
                {
                    "score": float(point.score),
                    "relative_path": str(payload.get("relative_path", "")),
                    "chunk_index": int(payload.get("chunk_index", 0)),
                    "start_line": int(payload.get("start_line", 0)),
                    "end_line": int(payload.get("end_line", 0)),
                    "content": str(payload.get("content", "")),
                }
            )

        return results

