
"""
Experiment utilities:
  - Compare different memory / prompt strategies.
  - Report token usage and qualitative behaviors.
"""
from __future__ import annotations
from typing import Dict, Any
from .config import exp as exp_cfg
from .simulation import run_one_day


def run_all_strategies() -> Dict[str, Any]:
    results = {}
    for strat in exp_cfg.strategies:
        stats = run_one_day(strategy=strat)
        total_tokens = sum(stats["agent_tokens"].values())
        results[strat] = {
            "total_tokens": total_tokens,
            "per_agent": stats["agent_tokens"],
            "steps": stats["steps"],
            # Keep full history only for debugging ;
            "history_sample": stats["history"][:4],
        }
    return results
