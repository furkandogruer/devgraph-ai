"""
Chunking service for TypeScript files.

This milestone only prepares chunk metadata for later retrieval.
No embeddings, Qdrant, or LLM calls are implemented here.
"""

from __future__ import annotations

from typing import Dict, List

from app.services.scanner import scan_typescript_files


def chunk_lines(
    lines: List[str],
    *,
    chunk_size_lines: int,
    overlap_lines: int,
    relative_path: str,
) -> List[Dict[str, object]]:
    """
    Split a list of lines into overlapping chunks.

    Line numbering in the output is 1-based (friendly for humans and editors).

    Args:
        lines: File content split by lines (without newline characters).
        chunk_size_lines: Maximum number of lines in each chunk.
        overlap_lines: Number of lines to overlap between adjacent chunks.
        relative_path: File path to attach to each chunk.

    Returns:
        List of chunk dictionaries:
          - relative_path
          - chunk_index
          - start_line
          - end_line
          - content
    """
    if chunk_size_lines <= 0:
        raise ValueError("chunk_size_lines must be > 0")
    if overlap_lines < 0:
        raise ValueError("overlap_lines must be >= 0")
    if overlap_lines >= chunk_size_lines:
        raise ValueError("overlap_lines must be smaller than chunk_size_lines")

    if not lines:
        return []

    step = chunk_size_lines - overlap_lines
    chunks: List[Dict[str, object]] = []

    chunk_index = 0
    start = 0
    while start < len(lines):
        end = min(start + chunk_size_lines, len(lines))  # end is exclusive

        chunk_content = "\n".join(lines[start:end])
        chunks.append(
            {
                "relative_path": relative_path,
                "chunk_index": chunk_index,
                "start_line": start + 1,  # convert to 1-based
                "end_line": end,  # end is exclusive -> becomes inclusive 1-based
                "content": chunk_content,
            }
        )

        chunk_index += 1
        start += step

    return chunks


def chunk_typescript_files(
    repo_path: str,
    *,
    chunk_size_lines: int = 40,
    overlap_lines: int = 5,
) -> List[Dict[str, object]]:
    """
    Scan a repository for TypeScript files, then chunk each file's content.

    Returns a flat list of chunk dictionaries (each chunk includes its relative_path).
    """
    file_infos = scan_typescript_files(repo_path)

    all_chunks: List[Dict[str, object]] = []
    for info in file_infos:
        relative_path = str(info["relative_path"])
        content = str(info["content"])
        # splitlines() removes trailing newline characters; we store chunks as join("\n")
        lines = content.splitlines()

        chunks = chunk_lines(
            lines,
            chunk_size_lines=chunk_size_lines,
            overlap_lines=overlap_lines,
            relative_path=relative_path,
        )
        all_chunks.extend(chunks)

    return all_chunks

