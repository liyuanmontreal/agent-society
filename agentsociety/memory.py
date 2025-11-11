
"""
Lightweight memory module inspired by Generative Agents & Aeiva-style memory.

Goals:
  - Store observations as text chunks.
  - Support retrieval by recency & importance without heavy embedding infra (v1).
  - Provide summarization hooks for token saving.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Any
import math
import time


@dataclass
class MemoryItem:
    content: str
    timestamp: float
    importance: float = 0.5
    source: str = ""


@dataclass
class MemoryStore:
    items: List[MemoryItem] = field(default_factory=list)

    def add(self, content: str, importance: float = 0.5, source: str = "") -> None:
        self.items.append(MemoryItem(content=content, importance=importance, timestamp=time.time(), source=source))

    def _score(self, item: MemoryItem, now: float) -> float:
        # Simple recency decay + importance
        age_hours = (now - item.timestamp) / 3600.0
        recency = math.exp(-age_hours / 12.0)
        return 0.7 * item.importance + 0.3 * recency

    def retrieve_topk(self, k: int = 8) -> List[MemoryItem]:
        now = time.time()
        scored = sorted(self.items, key=lambda it: self._score(it, now), reverse=True)
        return scored[:k]

    def summarize(self, compression_ratio: float = 0.4) -> str:
        """
        Naive summary: keep top memories, concatenate & compress by truncation.
        In experiments, you can replace this with an LLM-based summarizer.
        """
        if not self.items:
            return ""
        top = self.retrieve_topk(k=min(16, len(self.items)))
        text = " ".join(it.content for it in top)
        max_len = int(len(text) * compression_ratio)
        if max_len <= 0:
            return ""
        return text[:max_len]


def build_context_from_memory(
    store: MemoryStore,
    strategy: str = "retrieval_topk_8",
    compression_ratio: float = 0.4,
    k: int = 8,
) -> str:
    if strategy == "naive_full_context":
        return "\n".join(it.content for it in store.items)
    if strategy == "compressed_summary":
        return store.summarize(compression_ratio)
    if strategy == "hybrid_summary_topk":
        summary = store.summarize(compression_ratio)
        top = store.retrieve_topk(k)
        tail = "\n".join(it.content for it in top)
        return f"[SUMMARY]{summary}\n[TOP]{tail}"
    # default: retrieval_topk_8
    top = store.retrieve_topk(k)
    return "\n".join(it.content for it in top)
