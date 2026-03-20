"""
Index API.

This route starts repository indexing:
scan -> chunk -> embed -> store in Qdrant.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.indexing_service import index_repository

router = APIRouter(prefix="/index", tags=["index"])


class IndexRepositoryRequest(BaseModel):
    """Request payload for repository indexing."""

    repo_path: str = Field(..., description="Local repository path to index")
    collection_name: str = Field(
        default="devgraph_chunks",
        description="Qdrant collection name",
    )
    chunk_size_lines: int = Field(default=40, ge=1)
    overlap_lines: int = Field(default=5, ge=0)


@router.post(
    "/repository",
    responses={
        400: {"description": "Invalid path or chunk settings"},
        500: {"description": "Unexpected indexing failure"},
    },
)
def index_repository_endpoint(payload: IndexRepositoryRequest) -> dict:
    """
    Index a local repository into Qdrant and return summary stats.
    """
    try:
        result = index_repository(
            payload.repo_path,
            collection_name=payload.collection_name,
            chunk_size_lines=payload.chunk_size_lines,
            overlap_lines=payload.overlap_lines,
        )
    except (NotADirectoryError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        # Keep unexpected infra/API failures explicit for now.
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "repo_path": str(Path(payload.repo_path).resolve()),
        "count_files": result["count_files"],
        "count_chunks": result["count_chunks"],
        "count_indexed": result["count_indexed"],
        "collection_name": result["collection_name"],
    }

