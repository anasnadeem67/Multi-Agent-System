"""
agents/orchestrator.py  —  Master Coordinator
"""

import json
import uuid
import re
from agents.base_agent import BaseAgent
from communication.message_bus import MessageType

AGENT_REGISTRY = {
    "research": {
        "name": "ResearchAgent",
        "description": "Web research, market data, competitor info",
        "keywords": ["search","research","find","latest","news","trend","data","what is","who is"],
    },
    "analyst": {
        "name": "AnalystAgent",
        "description": "SWOT, financial analysis, strategy, competitive analysis",
        "keywords": ["analyze","analysis","swot","financial","roi","profit","strategy","competitive","market"],
    },
    "planner": {
        "name": "PlannerAgent",
        "description": "Task planning, roadmaps, execution plans, timelines",
        "keywords": ["plan","roadmap","timeline","steps","launch","execute","schedule","phases","milestones"],
    },
    "writer": {
        "name": "WriterAgent",
        "description": "Final reports, executive summaries, documentation",
        "keywords": ["report","summary","write","document","present","final"],
    },
}

FULL_PIPELINE  = ["research", "analyst", "planner", "writer"]


class Orchestrator(BaseAgent):
    def __init__(self, bus, progress_callback=None):
        super().__init__(
            name="Orchestrator",
            role="Master Coordinator & Task Delegator",
            description="Analyses user goals, delegates to specialist agents, synthesizes final output.",
            bus=bus,
        )
        self.progress_callback = progress_callback or (lambda msg: None)

        # Import here to avoid circular issues
        from agents.research_agent import ResearchAgent
        from agents.analyst_agent  import AnalystAgent
        from agents.planner_agent  import PlannerAgent
        from agents.writer_agent   import WriterAgent

        self._agents = {
            "research": ResearchAgent(bus),
            "analyst":  AnalystAgent(bus),
            "planner":  PlannerAgent(bus),
            "writer":   WriterAgent(bus),
        }

    # ─────────────────────────────────────────
    # MAIN ENTRY POINT
    # ─────────────────────────────────────────

    def run(self, task: str, task_id: str = None, context: str = "") -> tuple:
        if not task_id:
            task_id = str(uuid.uuid4())[:8]

        self._send("BUS", MessageType.SYSTEM,
                   f"New task (id={task_id}): {task[:100]}", task_id)

        self.progress_callback("🧠 Orchestrator analyzing task...")

        # Decide pipeline using keyword matching (no LLM needed — reliable)
        pipeline = self._decide_pipeline_keywords(task)

        self._send("BUS", MessageType.SYSTEM,
                   f"Pipeline: {' → '.join([AGENT_REGISTRY[a]['name'] for a in pipeline])}",
                   task_id)

        self.progress_callback(
            f"📋 Pipeline: {' → '.join([AGENT_REGISTRY[a]['name'] for a in pipeline])}"
        )

        results = {}
        accumulated_context = context

        for agent_key in pipeline:
            agent      = self._agents[agent_key]
            agent_name = AGENT_REGISTRY[agent_key]["name"]

            self._send(agent_name, MessageType.TASK_DELEGATION,
                       f"Handle: {task}", task_id,
                       {"context": accumulated_context[:500]})

            self.progress_callback(f"🔧 {agent_name} working...")

            try:
                result = agent.run(task, task_id, accumulated_context)
                if not result or not result.strip():
                    result = f"⚠️ {agent_name} returned empty result."
                results[agent_key] = result
                accumulated_context = result[:800]
            except Exception as e:
                err = f"❌ {agent_name} error: {str(e)}"
                results[agent_key] = err
                self._send("BUS", MessageType.ERROR, err, task_id)
                # Don't break — continue with next agent

            self.progress_callback(f"✅ {agent_name} complete.")

        self._send("BUS", MessageType.SYSTEM,
                   f"Task {task_id} complete.", task_id)

        last_key     = pipeline[-1]
        final_answer = results.get(last_key, "")

        # If final answer is empty, concatenate all results
        if not final_answer.strip():
            final_answer = "\n\n---\n\n".join(
                f"**{AGENT_REGISTRY[k]['name']}:**\n{v}"
                for k, v in results.items() if v and v.strip()
            )

        if not final_answer.strip():
            final_answer = "⚠️ No output generated. Check your API key and model in .env"

        return final_answer, results, pipeline

    # ─────────────────────────────────────────
    # PIPELINE DECISION — keyword based (reliable)
    # ─────────────────────────────────────────

    def _decide_pipeline_keywords(self, task: str) -> list:
        task_lower = task.lower()
        needed = set()

        for agent_key, info in AGENT_REGISTRY.items():
            for kw in info["keywords"]:
                if kw in task_lower:
                    needed.add(agent_key)
                    break

        # Always include writer for final output
        needed.add("writer")

        # Enforce order
        ordered = [k for k in FULL_PIPELINE if k in needed]

        # If only writer matched (very short query) — use full pipeline
        if ordered == ["writer"]:
            return FULL_PIPELINE

        self._send("BUS", MessageType.SYSTEM,
                   f"Keyword routing → {ordered}", "system")
        return ordered
