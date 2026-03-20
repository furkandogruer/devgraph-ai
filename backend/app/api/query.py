"""
Query API.

This route performs semantic retrieval from Qdrant.
It does not generate final answers yet.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.answer_service import generate_grounded_answer
from app.services.retrieval_service import search_relevant_chunks

router = APIRouter(prefix="/query", tags=["query"])


class SearchRequest(BaseModel):
    """Request payload for semantic chunk search."""

    query: str = Field(..., description="Natural language query")
    collection_name: str = Field(default="devgraph_chunks")
    limit: int = Field(default=5, ge=1)


class AnswerRequest(BaseModel):
    """Request payload for grounded answer generation."""

    query: str = Field(..., description="Natural language question")
    collection_name: str = Field(default="devgraph_chunks")
    limit: int = Field(default=5, ge=1)


@router.post(
    "/search",
    responses={
        400: {"description": "Invalid query or parameters"},
        500: {"description": "Unexpected retrieval failure"},
    },
)
def search_chunks(payload: SearchRequest) -> dict:
    """
    Search Qdrant for the most similar indexed chunks to the query.
    """
    try:
        results = search_relevant_chunks(
            payload.query,
            collection_name=payload.collection_name,
            limit=payload.limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "query": payload.query,
        "collection_name": payload.collection_name,
        "count_results": len(results),
        "results": results,
    }


@router.post(
    "/answer",
    responses={
        400: {"description": "Invalid query or parameters"},
        500: {"description": "Unexpected answer generation failure"},
    },
)
def answer_query(payload: AnswerRequest) -> dict:
    """
    Generate a grounded answer from retrieved code chunks.
    """
    try:
        result = generate_grounded_answer(
            payload.query,
            collection_name=payload.collection_name,
            limit=payload.limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    sources = result["sources"]
    return {
        "query": payload.query,
        "collection_name": payload.collection_name,
        "answer": result["answer"],
        "count_results": len(sources),
        "sources": sources,
    }

