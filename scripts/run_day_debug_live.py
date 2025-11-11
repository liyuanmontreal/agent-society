#!/usr/bin/env python3
"""
run_day_debug_live.py
---------------------
🔹 实时打印每一步执行进度、耗时、模型信息、token 统计。
🔹 无需修改 simulation.py 内部逻辑。
"""

import os,sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import time
import json
from dotenv import load_dotenv
from datetime import datetime

# === 1 自动加载 .env ===
load_dotenv()

# === 2 导入你的函数 ===
try:
    from agentsociety.simulation import run_one_day  # 如果你用 v1
except ImportError:
    try:
        from agentsociety.simulation import run_classroom_day as run_one_day  # classroom 版本
    except ImportError:
        from agentsociety.simulation import run_society_day as run_one_day  # society 版本

from agentsociety.config import LLMConfig


def run_with_progress(profiles=None):
    """外层包装器：监控执行时间 + 打印进度"""
    llm_cfg = LLMConfig()

    print("========== Agent Society Live Debug ==========")
    print(f" Model: {llm_cfg.model}")
    print(f" API Base: {llm_cfg.api_base}")
    print(f" Temperature: {llm_cfg.temperature}")
    print(f" Max Tokens: {llm_cfg.max_tokens}")
    print("==============================================\n")

    t0 = time.time()
    print(f"[{datetime.now().strftime('%H:%M:%S')}]  Simulation started.\n")

    # 实时监控包装
    step = 0
    last_update = time.time()

    def progress_hook(event=None):
        """在 simulation 中手动调用这个函数以便实时打印"""
        nonlocal step, last_update
        step += 1
        now = time.time()
        dt = now - last_update
        last_update = now
        print(f"[Step {step}] completed in {dt:.2f}s", end="")
        if event:
            print(f" → {event}")
        else:
            print()

    # === 执行主函数 ===
    try:
        #stats = run_one_day(profiles)
        stats = run_one_day(strategy="retrieval_topk_8", debug=True, progress_callback=progress_hook)

    except Exception as e:
        print(f"❌ Error during simulation: {e}")
        raise

    t1 = time.time()
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}]  Simulation completed in {t1 - t0:.2f}s")

    # === 输出结果概要 ===
    if isinstance(stats, dict):
        if "token_usage" in stats:
            print("\n Token usage:")
            for k, v in stats["token_usage"].items():
                print(f"  - {k}: {v}")
        if "history_sample" in stats:
            print("\n🗣️ Sample dialogues:")
            for h in stats["history_sample"][:5]:
                print(f"  [{h.get('time','?')}] {h['pair'][0]} ↔ {h['pair'][1]}: {h['messages']}")
    else:
        print("⚠️ No detailed stats returned.")
    print("==============================================")


if __name__ == "__main__":
    # 默认使用 classroom profiles
    profiles = os.path.join("data", "profiles_classroom.yaml")
    if not os.path.exists(profiles):
        profiles = None
    run_with_progress(profiles)
