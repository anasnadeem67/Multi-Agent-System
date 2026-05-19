"""
tools/agent_tools.py
─────────────────────────────────────────────
Shared tools available to specialist agents.
"""

import math
import re
import datetime

try:
    from duckduckgo_search import DDGS
    _DDGS_AVAILABLE = True
except ImportError:
    _DDGS_AVAILABLE = False


def web_search(query: str) -> str:
    if not _DDGS_AVAILABLE:
        return f"[Web search unavailable] Query was: {query}"
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=3):
                results.append(f"• {r['title']}\n  {r['body'][:200]}\n  🔗 {r['href']}")
        return ("🔍 Search: " + query + "\n\n" + "\n\n".join(results)) if results else f"No results for: {query}"
    except Exception as e:
        return f"Search error: {e}"


def calculate(expression: str, label: str = "") -> str:
    try:
        allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
        allowed.update({"abs": abs, "round": round, "min": min, "max": max})
        safe = re.sub(r"[^0-9+\-*/().% ]", "", expression)
        result = eval(safe, {"__builtins__": {}}, allowed)
        return f"🧮 {label}\n   {expression} = {result:,.4f}"
    except Exception as e:
        return f"Calc error: {e}"


def format_table(headers: list, rows: list) -> str:
    widths = [max(len(str(h)), max((len(str(r[i])) for r in rows), default=0))
              for i, h in enumerate(headers)]
    sep  = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    head = "|" + "|".join(f" {h:<{widths[i]}} " for i, h in enumerate(headers)) + "|"
    body = "\n".join(
        "|" + "|".join(f" {str(r[i]):<{widths[i]}} " for i in range(len(headers))) + "|"
        for r in rows
    )
    return f"{sep}\n{head}\n{sep}\n{body}\n{sep}"


def now_str() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
