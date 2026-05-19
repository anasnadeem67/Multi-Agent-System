"""
agents/analyst_agent.py
─────────────────────────────────────────────
Analyst Agent — performs SWOT, financial analysis,
market analysis, and structured business reports.
"""

from agents.base_agent import BaseAgent
from communication.message_bus import MessageType
from tools.agent_tools import calculate, now_str


class AnalystAgent(BaseAgent):
    def __init__(self, bus):
        super().__init__(
            name="AnalystAgent",
            role="Business Analyst & Strategy Expert",
            description="Performs SWOT, financial modelling, competitive analysis, and strategic insights.",
            bus=bus,
        )

    def run(self, task: str, task_id: str, context: str = "") -> str:
        self._send("Orchestrator", MessageType.STATUS_UPDATE,
                   f"Starting analysis: {task[:80]}...", task_id)

        # Pull any research already done for this task
        research_memory = self._recall(f"research_{task_id}")
        combined_context = f"{context}\n\nResearch findings:\n{research_memory}" if research_memory else context

        system = """You are a senior business analyst and strategy consultant.
Your job: produce deep, structured business analysis.

Depending on the task, provide ONE or MORE of these sections (only what's relevant):

## 📊 SWOT Analysis
| | Strengths | Weaknesses |
|---|---|---|
| Internal | ... | ... |

## 📈 Market Analysis
- Market size, trends, growth rate
- Key competitors

## 💰 Financial Analysis
- Revenue projections
- Cost structure
- Break-even estimate

## 🎯 Strategic Recommendations
1. (Actionable recommendation)
2. ...
3. ...

## ⚠️ Key Risks
- (Risk items)

Be specific, data-driven, and use numbers where possible.
Write as a professional consultant report."""

        user_msg = f"""Analysis Task: {task}

Context / Research:
{combined_context if combined_context else 'No prior context.'}

Perform a thorough business analysis for the above task."""

        result = self._call_llm(system, user_msg, max_tokens=1200)

        self._remember(f"analysis_{task_id}", result[:500])

        self._send("Orchestrator", MessageType.TASK_RESULT,
                   result, task_id, {"agent": self.name})
        return result
