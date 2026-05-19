"""
agents/writer_agent.py
─────────────────────────────────────────────
Writer Agent — produces polished final reports,
executive summaries, and professional documents.
"""

from agents.base_agent import BaseAgent
from communication.message_bus import MessageType
from tools.agent_tools import now_str


class WriterAgent(BaseAgent):
    def __init__(self, bus):
        super().__init__(
            name="WriterAgent",
            role="Business Writer & Report Specialist",
            description="Synthesizes all agent outputs into polished executive reports and summaries.",
            bus=bus,
        )

    def run(self, task: str, task_id: str, context: str = "") -> str:
        self._send("Orchestrator", MessageType.STATUS_UPDATE,
                   f"Writing final report for: {task[:80]}...", task_id)

        research = self._recall(f"research_{task_id}")
        analysis = self._recall(f"analysis_{task_id}")
        plan     = self._recall(f"plan_{task_id}")

        all_inputs = "\n\n---\n\n".join(filter(None, [
            f"RESEARCH:\n{research}",
            f"ANALYSIS:\n{analysis}",
            f"PLAN:\n{plan}",
            f"EXTRA CONTEXT:\n{context}" if context else "",
        ]))

        system = """You are an executive business writer.
Your job: synthesize research, analysis, and plans into a polished, professional executive report.

Format:
─────────────────────────────────────────
📋 EXECUTIVE REPORT
─────────────────────────────────────────
**Subject:** (topic)
**Date:** (today)
**Prepared by:** Multi-Agent Business System

## Executive Summary
(3-4 sentences capturing the essence)

## Key Findings
(Bullet points — most important takeaways)

## Strategic Analysis
(Condensed SWOT or key insights)

## Recommended Action Plan
(Top 5 prioritized actions with owners)

## Conclusion
(Forward-looking 2-3 sentence wrap-up)

─────────────────────────────────────────

Write in a confident, professional, C-suite tone. Be concise but comprehensive."""

        user_msg = f"""Original task: {task}

Inputs from all agents:
{all_inputs}

Today: {now_str()}

Write the final executive report synthesizing all the above."""

        result = self._call_llm(system, user_msg, max_tokens=1200)

        self._send("Orchestrator", MessageType.TASK_RESULT,
                   result, task_id, {"agent": self.name, "is_final": True})
        return result
