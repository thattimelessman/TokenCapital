"""
OWNER: Agraj
Exact-match caching layer.

Phase 1: in-memory dict (zero setup, good for development and unit tests).
Phase 2: swap the storage backend to Redis without changing the public
interface (lookup/store) — that's the whole point of wrapping it in a class.

IMPORTANT: cache key is a normalized hash of the prompt, not the raw prompt
string. Normalize (strip whitespace, lowercase) before hashing so trivial
formatting differences don't cause artificial cache misses.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Optional

from app.schemas import CacheResult


@dataclass
class _CacheEntry:
    response: str
    cost_at_time_of_storage: float


class ExactMatchCache:
    def __init__(self):
        # Phase 1: plain dict. Phase 2: replace with Redis client, same methods.
        self._store: dict[str, _CacheEntry] = {}

    @staticmethod
    def _normalize_key(prompt: str) -> str:
        normalized = prompt.strip().lower()
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    def lookup(self, prompt: str) -> CacheResult:
        key = self._normalize_key(prompt)
        entry = self._store.get(key)
        if entry is None:
            return CacheResult(hit=False, cache_key=key)
        return CacheResult(
            hit=True,
            cached_response=entry.response,
            avoided_cost_usd=entry.cost_at_time_of_storage,
            cache_key=key,
        )

    def store(self, prompt: str, response: str, estimated_cost: float) -> None:
        key = self._normalize_key(prompt)
        self._store[key] = _CacheEntry(response=response, cost_at_time_of_storage=estimated_cost)

    def size(self) -> int:
        """Useful for the dashboard / experiment harness to report cache stats."""
        return len(self._store)

    def clear(self) -> None:
        """Needed between experiment runs so cache state doesn't leak across strategies."""
        self._store.clear()
