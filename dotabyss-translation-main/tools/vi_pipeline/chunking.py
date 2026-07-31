"""Semantic chunk helpers for ordered flat scene objects."""

from __future__ import annotations

from typing import Any


ChunkRange = tuple[int, int]


def chunk_ranges(
    entry_count: int,
    chunk_size: int = 30,
) -> list[ChunkRange]:
    """Return every translation range required for the complete scene.

    Ranges use Python's half-open convention: [start, end).
    This function never truncates ranges based on delegation concurrency.
    """
    if entry_count < 0:
        raise ValueError("entry_count must be greater than or equal to 0")

    if chunk_size < 1:
        raise ValueError("chunk_size must be greater than or equal to 1")

    return [
        (start, min(start + chunk_size, entry_count))
        for start in range(0, entry_count, chunk_size)
    ]


def delegation_waves(
    ranges: list[ChunkRange],
    max_concurrent: int = 3,
) -> list[list[ChunkRange]]:
    """Group complete chunk ranges into delegation waves.

    The number of chunks in the scene is unlimited. Only the number processed
    concurrently in one wave is restricted.
    """
    if max_concurrent < 1:
        raise ValueError("max_concurrent must be greater than or equal to 1")

    return [
        ranges[start:start + max_concurrent]
        for start in range(0, len(ranges), max_concurrent)
    ]


def context_entries(
    entries: list[dict[str, Any]],
    start: int,
    end: int,
    radius: int = 5,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return read-only context before and after a translation range."""
    if radius < 0:
        raise ValueError("radius must be greater than or equal to 0")

    if not 0 <= start <= end <= len(entries):
        raise ValueError(
            "expected 0 <= start <= end <= len(entries), "
            f"got start={start}, end={end}, len={len(entries)}"
        )

    before = entries[max(0, start - radius):start]
    after = entries[end:min(len(entries), end + radius)]

    return before, after
