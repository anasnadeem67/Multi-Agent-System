# 🤝 Multi-Agent Business System
**Nexe-Agent Internship — Advanced Task 2**

## Architecture
```
User Query
    ↓
🎯 Orchestrator Agent  ← decides which agents to use
    ↓ delegates via MessageBus
    ├── 🔍 ResearchAgent   → web search & data gathering
    ├── 📊 AnalystAgent    → SWOT, financial, competitive analysis
    ├── 📋 PlannerAgent    → roadmaps, timelines, task plans
    └── ✍️ WriterAgent     → final executive report
         ↓
    Final Answer → User
```

## Setup
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your OpenRouter API key
3. `streamlit run ui/app.py`

## Key Features
- **Separate Agents**: 4 specialist agents + 1 orchestrator
- **Communication Layer**: MessageBus with full audit log
- **Task Delegation**: Orchestrator uses LLM to route tasks to right agents
- **Shared Memory**: Agents share findings across the pipeline
- **Live UI**: See agent states, bus messages, and individual results in real time
