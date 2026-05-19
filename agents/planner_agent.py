"""
agents/planner_agent.py
─────────────────────────────────────────────
Planner Agent — creates detailed action plans,
timelines, task breakdowns, and execution roadmaps.
"""

from agents.base_agent import BaseAgent
from communication.message_bus import MessageType
from tools.agent_tools import now_str


class PlannerAgent(BaseAgent):
    def __init__(self, bus):
        super().__init__(
            name="PlannerAgent",
            role="Project Planner & Execution Strategist",
            description="Creates detailed step-by-step plans, timelines, milestones, and execution roadmaps.",
            bus=bus,
        )

    def run(self, task: str, task_id: str, context: str = "") -> str:
        self._send("Orchestrator", MessageType.STATUS_UPDATE,
                   f"Building execution plan: {task[:80]}...", task_id)

        research  = self._recall(f"research_{task_id}")
        analysis  = self._recall(f"analysis_{task_id}")

        combined  = "\n\n".join(filter(None, [context, research, analysis]))

        system = """You are a world-class project manager and business execution strategist.
Your job: turn a goal into a concrete, actionable plan.

Always structure your plan as:

## 🎯 Goal
(Restate the goal clearly)

## 📋 Execution Plan

### Phase 1 — Foundation (Week 1-2)
| # | Task | Owner | Priority | Duration |
|---|------|-------|----------|----------|
| 1 | ... | ... | 🔴 High | 2 days |

### Phase 2 — Build (Week 3-4)
(same table format)

### Phase 3 — Launch (Week 5-6)
(same table format)

### Phase 4 — Optimize (Week 7-8)
(same table format)

## 📅 Key Milestones
| Milestone | Target Date | Success Metric |
|-----------|-------------|----------------|

## 💡 Critical Success Factors
1. ...
2. ...
3. ...

## ⚠️ Risk Mitigation
| Risk | Likelihood | Mitigation |
|------|-----------|------------|

Be specific with task names, durations, and owners (e.g. CEO, Dev Team, Marketing).
Make it immediately executable."""

        user_msg = f"""Planning Task: {task}

Prior research and analysis:
{combined if combined else 'None available — plan from scratch.'}

Today's date: {now_str()}

Create a detailed, phased execution plan."""

        result = self._call_llm(system, user_msg, max_tokens=1400)

        self._remember(f"plan_{task_id}", result[:500])

        self._send("Orchestrator", MessageType.TASK_RESULT,
                   result, task_id, {"agent": self.name})
        return result
