#!/usr/bin/env python3
"""
Debug version of run_day.py for Agent Society
---------------------------------------------
 支持 .env 自动加载
 打印模型配置与每步执行日志
 显示 agent 对话与耗时
 统计总 token 用量
"""

import os,sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import time
from dotenv import load_dotenv

# 自动加载 .env
load_dotenv()

from agentsociety.simulation import run_one_day  
from agentsociety.config import LLMConfig

def main():
    # === 1 打印当前模型配置 ===
    llm_cfg = LLMConfig()
    print("===== Agent Society Debug Run =====")
    print(f" Model: {llm_cfg.model}")
    print(f" API Base: {llm_cfg.api_base}")
    print(f" API Key: {'<set>' if llm_cfg.api_key else '<empty>'}")
    print(f" Temperature: {llm_cfg.temperature}")
    print(f" Max Tokens: {llm_cfg.max_tokens}")
    print("====================================\n")

    # ===  场景配置 ==
    scene_profiles = os.path.join("data", "profiles_classroom.yaml")
    if not os.path.exists(scene_profiles):
        print(f"⚠️  Warning: Missing {scene_profiles}, using fallback.")
        scene_profiles = None

    # ===  开始仿真 ===
    print("[INFO] Simulation started...\n")
    t0 = time.time()
    try:
        stats = run_one_day(scene_profiles, debug=True)  
    except Exception as e:
        print(f"❌ Error during simulation: {e}")
        raise
    t1 = time.time()

    # === 4 打印结果统计 ===
    print("\n===== Simulation Summary =====")
    print(f"⏱️  Total time: {t1 - t0:.2f} sec")
    if stats and isinstance(stats, dict):
        if "token_usage" in stats:
            print(" Token usage per agent:")
            for k, v in stats["token_usage"].items():
                print(f"   - {k}: {v} tokens")
        if "history_sample" in stats:
            print("\n🗣️  Sample Dialogues:")
            for h in stats["history_sample"][:5]:
                print(f"  [{h['time']}] {h['pair'][0]} ↔ {h['pair'][1]}: {h['messages']}")
    else:
        print("⚠️ No valid stats returned.")
    print("===============================")


# === 主程序入口 ===
if __name__ == "__main__":
    main()
