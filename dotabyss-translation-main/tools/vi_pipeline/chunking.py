"""Semantic chunk boundary helpers for ordered flat scene objects."""
from __future__ import annotations
from typing import Any


def chunk_ranges(entry_count: int, chunk_size: int = 30, max_chunks: int | None = None) -> list[tuple[int, int]]:
    if entry_count < 0 or chunk_size < 1:
        raise ValueError("invalid entry_count or chunk_size")
    ranges = [(start, min(start + chunk_size, entry_count)) for start in range(0, entry_count, chunk_size)]
    if max_chunks is not None and len(ranges) > max_chunks:
        # max_chunks limits one delegation batch, not the complete workspace.
        return ranges[:max_chunks]
    return ranges


def context_entries(entries: list[dict[str, Any]], start: int, end: int, radius: int = 5) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    return entries[max(0, start - radius):start], entries[end:min(len(entries), end + radius)]
