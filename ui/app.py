"""
ui/app.py — Multi-Agent System UI (Fixed)
Run: streamlit run ui/app.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from dotenv import load_dotenv
load_dotenv()

from communication.message_bus import MessageBus, MessageType
from agents.orchestrator import Orchestrator, AGENT_REGISTRY
from utils.log_utils import save_session, list_sessions, load_session

# ─── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent Business System",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
* { font-family: 'Inter', sans-serif; }
.stApp { background: #f8fafc; color: #1e293b; }

.mas-header {
    background: linear-gradient(135deg, #1d4ed8 0%, #7c3aed 100%);
    border-radius: 18px; padding: 2rem 2.5rem; margin-bottom: 1.5rem;
    box-shadow: 0 8px 32px #1d4ed825; display: flex; align-items: center; gap: 1.5rem;
}
.mas-header h1 { font-size: 1.9rem; font-weight: 700; color: #fff; margin: 0; }
.mas-header p  { color: #c4b5fd; margin: .25rem 0 0; font-size: .9rem; }

.agent-card {
    background: #fff; border: 2px solid #e2e8f0; border-radius: 14px;
    padding: 1rem; text-align: center; box-shadow: 0 2px 8px #00000008;
}
.agent-card.working { border-color: #f59e0b; background: #fffbeb; }
.agent-card.done    { border-color: #16a34a; background: #f0fdf4; }
.agent-icon { font-size: 2rem; }
.agent-name { font-weight: 600; color: #1e293b; font-size: .85rem; margin-top: .3rem; }
.agent-status { font-size: .75rem; margin-top: .3rem; }
.s-idle    { color: #94a3b8; }
.s-working { color: #f59e0b; }
.s-done    { color: #16a34a; }

.chat-user {
    background: #eff6ff; border: 1px solid #bfdbfe;
    border-radius: 14px 14px 4px 14px;
    padding: 1rem 1.25rem; margin: .75rem 0; margin-left: 8%;
}
.chat-agent {
    background: #fff; border: 1px solid #e2e8f0;
    border-radius: 14px 14px 14px 4px;
    padding: 1rem 1.25rem; margin: .75rem 0; margin-right: 5%;
}

.bus-log {
    background: #0f172a; border-radius: 10px; padding: 1rem;
    font-family: 'JetBrains Mono', monospace; font-size: .75rem;
    color: #94a3b8; max-height: 320px; overflow-y: auto; line-height: 1.7;
}

section[data-testid="stSidebar"] { background: #fff !important; border-right: 1px solid #e2e8f0; }
.stTextArea textarea { background: #fff !important; border: 1px solid #cbd5e1 !important;
    border-radius: 10px !important; color: #1e293b !important; }
.stButton > button {
    background: linear-gradient(135deg, #1d4ed8, #7c3aed) !important;
    border: none !important; border-radius: 10px !important;
    color: #fff !important; font-weight: 600 !important; }
hr { border-color: #e2e8f0 !important; }
</style>
""", unsafe_allow_html=True)

# ─── SESSION STATE ────────────────────────────────────────────────────────────
defaults = {
    "history": [],
    "bus_messages": [],
    "shared_memory": {},
    "agent_states": {},
    "last_pipeline": [],
    "last_results": {},
    "total_runs": 0,
    "total_agents": 0,
    "pending_query": "",   # ← KEY FIX: store query before rerun
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

AGENT_META = {
    "Orchestrator": {"icon": "🎯"},
    "research":     {"icon": "🔍"},
    "analyst":      {"icon": "📊"},
    "planner":      {"icon": "📋"},
    "writer":       {"icon": "✍️"},
}

# ─── HEADER ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="mas-header">
  <div style="font-size:3rem">🤝</div>
  <div>
    <h1>Multi-Agent Business System</h1>
    <p>Separate Agents · Communication Layer · Task Delegation &nbsp;|&nbsp; Nexe-Agent Internship</p>
  </div>
</div>
""", unsafe_allow_html=True)

# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🤖 Agents")
    for key, info in AGENT_REGISTRY.items():
        meta = AGENT_META.get(key, {"icon": "🤖"})
        st.markdown(f"""
        <div style="background:#fff;border:1px solid #e2e8f0;border-radius:8px;
                    padding:.5rem .8rem;margin-bottom:.3rem;">
            {meta['icon']} <b>{info['name']}</b><br>
            <span style="color:#64748b;font-size:.75rem">{info['description']}</span>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    c1, c2 = st.columns(2)
    c1.metric("Total Runs", st.session_state.total_runs)
    c2.metric("Agents Used", st.session_state.total_agents)

    st.markdown("---")
    st.markdown("### 🧠 Shared Memory")
    if st.session_state.shared_memory:
        for k, v in list(st.session_state.shared_memory.items())[-5:]:
            st.caption(f"🔑 **{k}**: {v[:80]}...")
    else:
        st.caption("Empty — agents populate during runs.")

    st.markdown("---")
    if st.button("🗑️ Clear All"):
        for k in ["history","bus_messages","shared_memory","agent_states","last_pipeline","last_results","pending_query"]:
            st.session_state[k] = {} if k in ["shared_memory","agent_states","last_results"] else []
            if k == "pending_query": st.session_state[k] = ""
        st.rerun()

# ─── AGENT PIPELINE DISPLAY ──────────────────────────────────────────────────
st.markdown("#### 🔄 Agent Pipeline")
keys = ["Orchestrator", "research", "analyst", "planner", "writer"]
cols = st.columns(len(keys) * 2 - 1)
for i, key in enumerate(keys):
    meta   = AGENT_META[key]
    state  = st.session_state.agent_states.get(key, "idle")
    css    = {"idle": "", "working": "working", "done": "done"}.get(state, "")
    scls   = {"idle": "s-idle", "working": "s-working", "done": "s-done"}.get(state, "s-idle")
    stxt   = {"idle": "● Idle", "working": "⚙ Working...", "done": "✓ Done"}.get(state, "● Idle")
    name   = AGENT_REGISTRY[key]["name"] if key != "Orchestrator" else "Orchestrator"
    cols[i * 2].markdown(f"""
    <div class="agent-card {css}">
        <div class="agent-icon">{meta['icon']}</div>
        <div class="agent-name">{name}</div>
        <div class="agent-status {scls}">{stxt}</div>
    </div>""", unsafe_allow_html=True)
    if i < len(keys) - 1:
        cols[i*2+1].markdown('<div style="text-align:center;padding-top:1.8rem;color:#94a3b8;font-size:1.4rem">→</div>', unsafe_allow_html=True)

st.markdown("---")

# ─── LAYOUT ──────────────────────────────────────────────────────────────────
left, right = st.columns([3, 2])

with left:
    st.markdown("### 💬 Conversation")

    # Show history
    for msg in st.session_state.history:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-user"><b style="color:#1d4ed8">👤 You</b><br>{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-agent"><b style="color:#7c3aed">🤖 Multi-Agent System</b><br>{msg["content"]}</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Examples
    st.markdown("**💡 Examples:**")
    examples = [
        "Do full SWOT + market analysis for an EdTech startup in Pakistan",
        "Create a 60-day launch roadmap for a B2B SaaS product",
        "Research AI trends in 2025 and give strategic recommendations",
        "Analyze competitive landscape for food delivery apps in Karachi",
    ]
    ec = st.columns(2)
    for i, ex in enumerate(examples):
        if ec[i % 2].button(ex[:40] + "…", key=f"ex{i}"):
            st.session_state.pending_query = ex
            st.rerun()

    # Input box - prefill from pending_query or keep empty
    current_val = st.session_state.pending_query if st.session_state.pending_query else ""
    user_input = st.text_area(
        "Your business task:",
        value=current_val,
        placeholder="Describe your business challenge...",
        height=100,
        key="input_box",
    )

    submit = st.button("🚀 Run Multi-Agent System", use_container_width=True)

    # ── EXECUTION HAPPENS HERE, INSIDE left col, NO rerun before processing ──
    if submit:
        query = user_input.strip()
        if not query:
            st.warning("⚠️ Please type your business task first!")
        else:
            # Clear pending
            st.session_state.pending_query = ""

            # Update agent states
            st.session_state.agent_states = {k: "idle" for k in keys}
            st.session_state.agent_states["Orchestrator"] = "working"

            bus = MessageBus()
            bus.subscribe(lambda msg: st.session_state.bus_messages.append(msg.to_dict()))

            progress_box = st.empty()

            def progress(msg: str):
                progress_box.info(msg)
                for k in ["research", "analyst", "planner", "writer"]:
                    nm = AGENT_REGISTRY[k]["name"]
                    if nm in msg:
                        if "working" in msg.lower():
                            st.session_state.agent_states[k] = "working"
                        elif "complete" in msg.lower():
                            st.session_state.agent_states[k] = "done"

            with st.spinner("🤝 Agents collaborating... this may take 30-60 seconds"):
                try:
                    orch = Orchestrator(bus, progress_callback=progress)
                    final_answer, results, pipeline = orch.run(query)
                except Exception as e:
                    import traceback
                    final_answer = f"❌ Error: {str(e)}\n\n```\n{traceback.format_exc()}\n```"
                    results  = {}
                    pipeline = []

            progress_box.empty()

            # Mark done
            for k in pipeline:
                st.session_state.agent_states[k] = "done"
            st.session_state.agent_states["Orchestrator"] = "done"

            st.session_state.shared_memory.update(bus.get_all_memory())
            st.session_state.last_pipeline = pipeline
            st.session_state.last_results  = results

            st.session_state.history.append({"role": "user",      "content": query})
            st.session_state.history.append({"role": "assistant",  "content": final_answer})

            st.session_state.total_runs   += 1
            st.session_state.total_agents += len(pipeline)

            try:
                save_session(bus.to_log(), pipeline, query, {k: v[:300] for k,v in results.items()})
            except Exception:
                pass

            st.rerun()

with right:
    st.markdown("### 📡 Communication Bus")
    if st.session_state.bus_messages:
        type_colors = {
            "TASK_DELEGATION": "#60a5fa",
            "TASK_RESULT":     "#4ade80",
            "STATUS_UPDATE":   "#fbbf24",
            "MEMORY_SHARE":    "#c084fc",
            "ERROR":           "#f87171",
            "SYSTEM":          "#64748b",
        }
        lines = []
        for m in st.session_state.bus_messages[-25:]:
            color = type_colors.get(m["type"], "#94a3b8")
            lines.append(
                f'<span style="color:#475569">[{m["timestamp"]}]</span> '
                f'<span style="color:{color};font-weight:600">{m["type"]}</span> '
                f'<span style="color:#64748b">{m["sender"]} → {m["receiver"]}</span><br>'
                f'<span style="color:#94a3b8;padding-left:.8rem">{m["content"][:110]}</span>'
            )
        st.markdown(f'<div class="bus-log">{"<br>".join(lines)}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="bus-log" style="color:#475569">● Bus idle — waiting for agents...</div>', unsafe_allow_html=True)

    # Individual agent results
    if st.session_state.last_results:
        st.markdown("### 📋 Agent Results")
        for key, result in st.session_state.last_results.items():
            meta = AGENT_META.get(key, {"icon": "🤖"})
            name = AGENT_REGISTRY.get(key, {}).get("name", key)
            with st.expander(f"{meta['icon']} {name}"):
                st.markdown(result)
