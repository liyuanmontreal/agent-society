
"""
Agent definitions.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any
import random

from .memory import MemoryStore, build_context_from_memory
from .llm import LLMBackend, rough_token_count
from .prompts import CLASSROOM_SYSTEM, build_agent_prompt
from .config import society as society_cfg


@dataclass
class AgentProfile:
    name: str
    role: str
    personality: str
    goal: str


@dataclass
class Agent:
    profile: AgentProfile
    llm: LLMBackend
    memory: MemoryStore = field(default_factory=MemoryStore)
    token_used: int = 0

    def observe(self, event: str, importance: float = 0.5, source: str = "") -> None:
        self.memory.add(event, importance=importance, source=source)

    def decide(self, env_state: Dict[str, Any], strategy: str = "retrieval_topk_8") -> str:
        context = build_context_from_memory(
            self.memory,
            strategy=strategy,
            compression_ratio=society_cfg.summary_compression,
        )
        observation = env_state.get("observation", "")
        user_prompt = build_agent_prompt(
            name=self.profile.name,
            role=self.profile.role,
            goal=self.profile.goal,
            context=context,
            observation=observation,
        )

        # Rough token budget check (soft)
        est = rough_token_count(user_prompt) + rough_token_count(CLASSROOM_SYSTEM)
        if society_cfg.enable_token_budget and (
            self.token_used + est > society_cfg.daily_token_budget
        ):
            # Fall back to ultra-short heuristic response
            return "[SILENT_REFLECTION] I will just listen and take notes."

        reply = self.llm.chat(CLASSROOM_SYSTEM, user_prompt)
        self.token_used += est + rough_token_count(reply)
        # Store self-reflection as memory (short)
        self.memory.add(f"{self.profile.name} decided: {reply}", importance=0.6, source="self")
        return reply

    def maybe_reflect(self) -> None:
        if not society_cfg.enable_reflection:
            return
        # Simple probabilistic reflection
        if random.random() < 0.25:
            summary = self.memory.summarize(compression_ratio=society_cfg.summary_compression)
            if summary:
                self.memory.add(
                    f"Reflection of my recent experiences: {summary}",
                    importance=0.7,
                    source="reflection",
                )
