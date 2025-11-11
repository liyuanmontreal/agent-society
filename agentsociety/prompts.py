
"""
Prompt templates for agents.
Designed to be short to reduce token cost.
"""
CLASSROOM_SYSTEM = (
    "You are an autonomous student in a small class. "
    "Stay concise, concrete, and act in-character. "
    "Avoid long explanations. Think in short sentences."
)


def build_agent_prompt(name: str, role: str, goal: str, context: str, observation: str) -> str:
    return (
        f"Name: {name}. Role: {role}. Personal goal: {goal}.\n"
        f"Relevant context: {context}\n"
        f"Current situation: {observation}\n"
        "Decide ONE next action or short utterance (max 2 sentences)."
    )
