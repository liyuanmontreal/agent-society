
"""
Global configuration for Agent Society.
Adjust these values or override via environment variables / CLI.
"""

from dataclasses import dataclass, field
from typing import List
import os
from dotenv import load_dotenv

# 自动加载 .env 文件
load_dotenv()


@dataclass
class LLMConfig:
    """Configuration for the language model backend."""
    model: str = field(default_factory=lambda: os.getenv("AGENT_SOCIETY_MODEL", "phi3:mini"))
    api_base: str = field(default_factory=lambda: os.getenv("AGENT_SOCIETY_API_BASE", "http://localhost:11434/api"))
    api_key: str = field(default_factory=lambda: os.getenv("AGENT_SOCIETY_API_KEY", ""))
    max_tokens: int = 256
    temperature: float = 0.7


@dataclass
class SocietyConfig:
    num_agents: int =  12
    seed: int = 42
    locale: str = "en"
    max_steps_per_day: int = 32
    enable_reflection: bool = True
    reflection_every: int = 8  # steps
    enable_token_budget: bool = True
    daily_token_budget: int = 8000  # soft budget across all agents
    summary_compression: float = 0.4  # fraction length when summarizing memories


@dataclass
class ExperimentConfig:
    # Different memory / prompt strategies to test token saving
    strategies: List[str] = field(default_factory=lambda: [
        "naive_full_context",
        "retrieval_topk_8",
        "compressed_summary",
        "hybrid_summary_topk",
    ])


llm = LLMConfig()
society = SocietyConfig()
exp = ExperimentConfig()
