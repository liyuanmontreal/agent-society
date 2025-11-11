
"""
High-level simulation runner.
"""
from __future__ import annotations
from typing import List, Dict, Any
import random

from .config import society as society_cfg
from .llm import LLMBackend
from .agent import Agent, AgentProfile
from .environment import ClassroomEnv


DEFAULT_PROFILES = [
    ("Alice", "curious student", "enthusiastic, collaborative", "learn new concepts"),
    ("Bob", "quiet student", "observant, careful", "understand in depth"),
    ("Chloe", "class rep", "responsible, social", "keep class organized"),
    ("Daniel", "gamer", "playful, distracted", "balance fun and study"),
    ("Emma", "hardworking student", "serious, supportive", "help others"),
    ("Feng", "international student", "curious, reflective", "improve language skills"),
    ("Grace", "creative student", "imaginative", "bring new ideas"),
    ("Hiro", "tech enthusiast", "logical", "use AI tools wisely"),
    ("Ivy", "book lover", "calm", "connect topics to stories"),
    ("Jay", "skeptic", "critical thinker", "question assumptions"),
    ("Liu", "math fan", "precise", "solve challenging problems"),
    ("Mia", "artist", "expressive", "visualize concepts"),
]


def build_agents(num_agents: int = None) -> List[Agent]:
    num_agents = num_agents or society_cfg.num_agents
    llm = LLMBackend()
    random.seed(society_cfg.seed)
    chosen = DEFAULT_PROFILES[:num_agents]
    agents: List[Agent] = []
    for name, role, personality, goal in chosen:
        profile = AgentProfile(name=name, role=role, personality=personality, goal=goal)
        agents.append(Agent(profile=profile, llm=llm))
    return agents


# def run_one_day(strategy: str = "retrieval_topk_8", debug=False) -> Dict[str, Any]:
#     agents = build_agents()
#     if debug:
#         print(f"[DEBUG] Starting simulation with {len(agents)} agents")
        

#     env = ClassroomEnv(agents=agents)
#     for _ in range(society_cfg.max_steps_per_day):
#         env.step_once(strategy=strategy)
#     # Collect simple stats for analysis
#     stats = {
#         "steps": env.step,
#         "history": env.history,
#         "agent_tokens": {a.profile.name: a.token_used for a in agents},
#     }
   
#     return stats
def run_one_day(strategy: str = "retrieval_topk_8", debug=False, progress_callback=None) -> Dict[str, Any]:
    """
    Run one simulated classroom day with optional debug and live progress printing.

    Args:
        strategy (str): Memory retrieval strategy.
        debug (bool): Print debug info.
        progress_callback (Callable): Optional external function for real-time progress display.
    """
    agents = build_agents()
    env = ClassroomEnv(agents=agents)
    total_steps = society_cfg.max_steps_per_day

    if debug:
        print(f"[DEBUG] Starting simulation with {len(agents)} agents, {total_steps} steps")

    # === 逐步执行并打印进度 ===
    import time
    from datetime import datetime
    t0 = time.time()
    for step in range(total_steps):
        t_start = time.time()

        # 执行一步
        result = env.step_once(strategy=strategy)

        # 计算耗时
        dt = time.time() - t_start
        msg = f"[Step {step+1}/{total_steps}] done in {dt:.1f}s"

        # 如果环境返回了对话或事件，打印出来
        if isinstance(result, dict):
            pair = result.get("pair", ["?", "?"])
            message = result.get("message", "")
            msg += f" → {pair[0]} ↔ {pair[1]}: {message[:60]}..."

        # 输出或回调
        if progress_callback:
            progress_callback(msg)
        else:
            print(msg)

    # === 仿真结束 ===
    elapsed = time.time() - t0
    print(f"[{datetime.now().strftime('%H:%M:%S')}]  Simulation completed in {elapsed:.2f}s.")

    # === 汇总结果 ===
    stats = {
        "steps": env.step,
        "history": env.history,
        "agent_tokens": {a.profile.name: a.token_used for a in agents},
    }
    return stats

