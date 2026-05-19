"""
agents/base_agent.py  —  Abstract base class for all agents
"""

import os
from abc import ABC, abstractmethod
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Models that don't support tool calling — use direct text mode
NO_TOOL_MODELS = ["nvidia/", "google/gemma", "openchat", "cinematika",
                  "toppy", "mythomax", "remm", "noromaid"]


def get_llm_client() -> OpenAI:
    return OpenAI(
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url=os.getenv("BASE_URL", "https://openrouter.ai/api/v1"),
    )

def get_model() -> str:
    return os.getenv("MODEL", "mistralai/mistral-7b-instruct:free")


class BaseAgent(ABC):
    def __init__(self, name: str, role: str, description: str, bus):
        self.name        = name
        self.role        = role
        self.description = description
        self.bus         = bus
        self.client      = get_llm_client()
        self.model       = get_model()

    @abstractmethod
    def run(self, task: str, task_id: str, context: str = "") -> str:
        pass

    def _call_llm(self, system_prompt: str, user_message: str, max_tokens: int = 1500) -> str:
        """Call LLM with robust error handling and retries."""
        for attempt in range(2):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user",   "content": user_message},
                    ],
                    max_tokens=max_tokens,
                    temperature=0.4,
                )
                content = resp.choices[0].message.content
                if content and content.strip():
                    return content.strip()
                # Empty response — retry
                if attempt == 0:
                    continue
                return f"⚠️ {self.name}: Empty response from model. Try a different model in .env"
            except Exception as e:
                err = str(e)
                if attempt == 1:
                    return f"❌ {self.name} LLM error: {err}"
        return "⚠️ LLM call failed after retries."

    def _send(self, receiver: str, msg_type: str, content: str,
              task_id: str = None, metadata: dict = None):
        return self.bus.send(
            sender=self.name, receiver=receiver,
            msg_type=msg_type, content=content,
            task_id=task_id, metadata=metadata or {},
        )

    def _remember(self, key: str, value: str):
        self.bus.remember(key, value, source_agent=self.name)

    def _recall(self, key: str) -> str:
        return self.bus.recall(key) or ""

    def __repr__(self):
        return f"<Agent: {self.name} | {self.role}>"
