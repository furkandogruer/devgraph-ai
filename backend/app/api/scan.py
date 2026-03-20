"""
Scan API: endpoint to inspect TypeScript files in a repository.

The API layer only handles HTTP concerns:
- read query parameters
- call the scanner service
- shape the JSON response or HTTP errors
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.services.scanner import scan_typescript_files
from app.services.chunker import chunk_typescript_files

router = APIRouter(prefix="/scan", tags=["scan"])


@router.get(
    "/repository",
    responses={400: {"description": "Invalid repository path"}},
)
def scan_repository(repo_path: str) -> dict:
    """
    Scan a repository directory and return basic metadata + content
    for all TypeScript (.ts and .tsx) files.

    Query parameter:
        repo_path: Path to the repository root on the server (e.g. /Users/me/my-project).

    Returns:
        JSON with:
          - repo_path: normalized absolute path
          - count: number of TypeScript files
          - files: list of file dictionaries (see scanner service for fields)
    """
    try:
        files = scan_typescript_files(repo_path)
    except NotADirectoryError as exc:
        # 400 = "bad request" – the client sent an invalid path
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    # Normalize repo_path for the response (absolute path)
    resolved = Path(repo_path).resolve()

    return {
        "repo_path": str(resolved),
        "count": len(files),
        "files": files,
    }


@router.get(
    "/chunks",
    responses={400: {"description": "Invalid repository path or chunk settings"}},
)
def scan_repository_chunks(
    repo_path: str, chunk_size_lines: int = 40, overlap_lines: int = 5
) -> dict:
    """
    Scan a repository and return line-range chunks for each TypeScript file.

    Query parameters:
        repo_path: Path to the repository root on the server.
        chunk_size_lines: Number of lines per chunk (default: 40).
        overlap_lines: Number of overlapping lines between chunks (default: 5).

    Returns:
        JSON:
          - repo_path: normalized absolute path
          - count_files: number of TypeScript files discovered
          - count_chunks: total number of chunks returned
          - chunks: list of chunk dictionaries
    """
    try:
        chunks = chunk_typescript_files(
            repo_path,
            chunk_size_lines=chunk_size_lines,
            overlap_lines=overlap_lines,
        )
    except NotADirectoryError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    resolved = Path(repo_path).resolve()
    # files are identified by relative_path inside each chunk
    files_with_chunks = len({c["relative_path"] for c in chunks})

    return {
        "repo_path": str(resolved),
        "count_files": files_with_chunks,
        "count_chunks": len(chunks),
        "chunks": chunks,
    }
