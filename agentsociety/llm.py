
"""
Simple OpenAI-compatible LLM wrapper.
You can plug in:
  - Local LLaMA / Qwen / DeepSeek via OpenAI-compatible API
  - Any provider that exposes /v1/chat/completions

This file is intentionally lightweight & dependency-free; use `requests`
so it works in most environments.
"""
import os
from typing import List, Dict, Any
import requests

from .config import llm as default_llm_config


class LLMBackend:
    def __init__(self, config=default_llm_config):
        self.config = config
        # Allow env overrides without editing code
        self.config.api_base = os.getenv("AGENT_SOCIETY_API_BASE", self.config.api_base)
        self.config.api_key = os.getenv("AGENT_SOCIETY_API_KEY", self.config.api_key)
        self.config.model = os.getenv("AGENT_SOCIETY_MODEL", self.config.model)

    def _request(self, messages: List[Dict[str, str]], max_tokens: int = None) -> str:
        base = self.config.api_base or os.getenv("OPENAI_BASE_URL", "")
        key = self.config.api_key or os.getenv("OPENAI_API_KEY", "")
        if not base:
            raise RuntimeError("No API base configured. Set AGENT_SOCIETY_API_BASE.")

        #  自动识别 Ollama vs OpenAI 路径
        if "localhost:11434" in base or "ollama" in base:
            url = base.rstrip("/") + "/chat"          # Ollama style
        else:
            url = base.rstrip("/") + "/chat/completions"  # OpenAI style

        headers = {"Content-Type": "application/json"}
        if key:
            headers["Authorization"] = f"Bearer {key}"

        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": max_tokens or self.config.max_tokens,
        }

        # resp = requests.post(url, headers=headers, json=payload, timeout=60)
        # resp.raise_for_status()
        # data = resp.json()

        import json
        try:
            resp = requests.post(url, headers=headers, json=payload, stream=True, timeout=300)
            resp.raise_for_status()

            full_reply = ""
            for line in resp.iter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line.decode("utf-8"))
                    if "message" in data and "content" in data["message"]:
                        full_reply += data["message"]["content"]
                    elif "response" in data:  # 部分 Ollama 版本字段名不同
                        full_reply += data["response"]
                except Exception:
                    # 忽略非 JSON 行
                    continue

            # #  兼容两种返回格式
            # if "message" in data.get("choices", [{}])[0]:
            #     return data["choices"][0]["message"]["content"].strip()
            # elif "response" in data:  # Ollama
            #     return data["response"].strip()
            # else:
            #     raise RuntimeError(f"Unexpected LLM response: {data}")

            # except requests.exceptions.ReadTimeout:
            #     print(f"[WARN] Timeout after {timeout}s, skipping.")
            #     return "(timeout)"
            return full_reply.strip()        
        
        except requests.exceptions.ReadTimeout:
            print(f"[WARN] Timeout after {timeout}s, skipping this response.")
            return "(timeout)"
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] LLM request failed: {e}")
            return "(error)"
        except Exception as e:
            print(f"[ERROR] Unexpected exception: {e}")
            return "(error)"





    def chat(self, system_prompt: str, user_prompt: str) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        return self._request(messages)


def rough_token_count(text: str) -> int:
    # Quick-and-dirty token approximation
    if not text:
        return 0
    return max(1, int(len(text.split()) * 1.3))
