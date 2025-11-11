
"""
Simple "classroom" environment for v1.
- Each step, pick a focus topic.
- Ask 1-2 agents to speak.
- Broadcast their messages as observations.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Any
import random

from .agent import Agent


TOPICS = [
    "today's math assignment",
    "group project on climate change",
    "upcoming exam preparation",
    "classroom rules and collaboration",
    "sharing weekend stories",
    "debate about using AI tools in homework",
]


@dataclass
class ClassroomEnv:
    agents: List[Agent]
    step: int = 0
    history: List[Dict[str, Any]] = field(default_factory=list)

    def next_topic(self) -> str:
        if self.step < len(TOPICS):
            return TOPICS[self.step]
        return random.choice(TOPICS)

    def step_once(self, strategy: str = "retrieval_topk_8") -> Dict[str, Any]:
        self.step += 1
        topic = self.next_topic()
        active = random.sample(self.agents, k=min(2, len(self.agents)))

        events = []
        for ag in active:
            env_state = {"observation": f"Class is discussing: {topic}"}
            reply = ag.decide(env_state, strategy=strategy)
            events.append({"speaker": ag.profile.name, "text": reply})

        # Broadcast events as observations
        for ev in events:
            msg = f"{ev['speaker']}: {ev['text']}"
            for ag in self.agents:
                importance = 0.7 if ev["speaker"] == ag.profile.name else 0.4
                ag.observe(msg, importance=importance, source="classroom")

        record = {"step": self.step, "topic": topic, "events": events}
    
            
        self.history.append(record)
            

        # Occasional reflection
        for ag in self.agents:
            ag.maybe_reflect()

        #  新增：返回结构化的对话摘要，供外层打印
        if len(active) == 2:
            a, b = active
            # 取前两条发言拼成简短摘要
            msg_preview = " / ".join(f"{ev['speaker']}: {ev['text']}" for ev in events[:2])
            return {
                "pair": [a.profile.name, b.profile.name],
                "message": msg_preview
            }
        elif len(active) == 1:
            a = active[0]
            return {"pair": [a.profile.name, a.profile.name],
                    "message": f"{a.profile.name}: {events[0]['text']}"}
        else:
            return {}
