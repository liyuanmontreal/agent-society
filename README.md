
# Agent Society 

A minimal, hackable simulation of a small agent society (classroom) built with:

- Open-source LLMs via OpenAI-compatible API (e.g., Llama / DeepSeek)
- Lightweight generative-agent style memory (observation + reflection)
- Token-cost-aware prompting strategies for comparison
- Simple environment (classroom discussion) easy to extend to office / hospital / village


## Quick Start

1. pip install -r requirements.txt
   pip install python-dotenv
1. set LLM（choose one）：
    
   - local Ollama / vLLM / LM Studio，expose `/v1/chat/completions`
     install Ollama: https://ollama.com/download
     ollama pull llama3:8b
     ollama run llama3:8b


   - or any OpenAI compitable service

   add to .env file
   ```bash
    AGENT_SOCIETY_API_BASE="http://localhost:11434/v1"
   AGENT_SOCIETY_MODEL="llama3"
   # if need：export AGENT_SOCIETY_API_KEY="xxx"
   ```

3. single day：
   ```bash
   #python scripts/run_day.py
   python scripts/run_day_debug_live.py
   ```

4. compare Token strategy：
   ```bash
   python scripts/run_experiments.py
   ```

## Built-in Strategies (Token Saving)

- `naive_full_context`: 所有记忆直接拼接（对照组，Token 多）
- `retrieval_topk_8`: 仅取得分最高的若干条记忆
- `compressed_summary`: 使用记忆摘要（v1 为截断，可改成 LLM 总结）
- `hybrid_summary_topk`: 摘要 + Top-K 记忆，兼顾全局 + 细节

观察输出中的：

- `total_tokens` / `agent_tokens`：估算不同策略的 Token 消耗差异
- `history_sample`：定性观察行为是否仍然连贯 / 有社交感


