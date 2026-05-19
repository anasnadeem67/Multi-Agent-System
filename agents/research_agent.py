"""
agents/research_agent.py
─────────────────────────────────────────────
Research Agent — gathers information, searches the web,
summarizes findings, provides data for other agents.
"""

from agents.base_agent import BaseAgent
from communication.message_bus import MessageType
from tools.agent_tools import web_search, now_str


class ResearchAgent(BaseAgent):
    def __init__(self, bus):
        super().__init__(
            name="ResearchAgent",
            role="Market Researcher & Information Analyst",
            description="Searches the web, gathers data, and produces concise research summaries.",
            bus=bus,
        )

    def run(self, task: str, task_id: str, context: str = "") -> str:
        self._send("Orchestrator", MessageType.STATUS_UPDATE,
                   f"Starting research task: {task[:80]}...", task_id)

        # Step 1 — Web search
        search_result = web_search(task)
        self._send("Orchestrator", MessageType.STATUS_UPDATE,
                   "Web search complete, synthesizing findings...", task_id)

        # Step 2 — LLM synthesis
        system = """You are a professional market research analyst.
Your job: synthesize raw search results into a clear, structured research summary.
Format:
## Research Summary
**Key Findings:**
- (3-5 bullet points)

**Market Context:**
(2-3 sentences)

**Data Points / Stats:**
- (any numbers or facts found)

**Sources:** (briefly mention)
Be concise, factual, and business-focused."""

        user_msg = f"""Task: {task}

Context provided: {context if context else 'None'}

Search results:
{search_result}

Produce a structured research summary."""

        result = self._call_llm(system, user_msg, max_tokens=800)

        # Save key findings to shared memory
        self._remember(f"research_{task_id}", result[:500])

        self._send("Orchestrator", MessageType.TASK_RESULT,
                   result, task_id, {"agent": self.name})
        return result
