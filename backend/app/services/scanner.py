"""
Repository scanner service.

Phase 2 goal for this module:
- Still find all TypeScript files (.ts and .tsx) under a given directory.
- Additionally read each file and return simple metadata and content.

This module stays free of HTTP / FastAPI concepts so it is easy to test and reuse.
"""

import os
from pathlib import Path
from typing import Dict, List

# File extensions we consider "TypeScript" for this project
TYPESCRIPT_EXTENSIONS = {".ts", ".tsx"}

# Directories we should never index (dependencies, build artifacts, VCS data, etc.)
IGNORED_DIRECTORIES = {
    "node_modules",
    ".git",
    "dist",
    "build",
    ".next",
    "coverage",
}


def should_ignore_directory(directory_name: str) -> bool:
    """
    Return True if a directory name should be skipped while scanning.

    Keeping this as a small helper makes the scan loop easier to read and easy
    to update later if we add/remove ignored folder names.
    """
    return directory_name in IGNORED_DIRECTORIES


def scan_typescript_files(repo_path: str) -> List[Dict[str, object]]:
    """
    Walk the directory tree at repo_path and return metadata for all .ts and .tsx files.

    The walk skips common non-source directories recursively:
      - node_modules
      - .git
      - dist
      - build
      - .next
      - coverage

    For each file we return a dictionary with:
      - relative_path: path relative to the repo root, using forward slashes
      - file_name: just the file name (e.g. "App.tsx")
      - extension: file extension (e.g. ".tsx")
      - size_bytes: file size in bytes (integer)
      - content: full file contents as a string

    Args:
        repo_path: Absolute or relative path to the repository root directory.

    Returns:
        List of file info dictionaries, sorted by relative_path.

    Raises:
        NotADirectoryError: If repo_path is not a directory.
    """
    root = Path(repo_path).resolve()

    if not root.is_dir():
        raise NotADirectoryError(f"Not a directory: {repo_path}")

    files: List[Dict[str, object]] = []

    for current_dir, dirnames, filenames in os.walk(root):
        # In-place filtering tells os.walk not to recurse into ignored directories.
        dirnames[:] = [
            dirname for dirname in dirnames if not should_ignore_directory(dirname)
        ]

        for filename in filenames:
            path = Path(current_dir) / filename

            if path.suffix not in TYPESCRIPT_EXTENSIONS:
                continue

            rel_path = path.relative_to(root).as_posix()
            content = path.read_text(encoding="utf-8", errors="replace")
            size_bytes = path.stat().st_size

            files.append(
                {
                    "relative_path": rel_path,
                    "file_name": path.name,
                    "extension": path.suffix,
                    "size_bytes": size_bytes,
                    "content": content,
                }
            )

    # Sort for deterministic output
    files.sort(key=lambda f: str(f["relative_path"]))
    return files
