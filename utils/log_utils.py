"""
utils/log_utils.py — Save & load session logs
"""

import json
import os
import datetime

LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOGS_DIR, exist_ok=True)


def save_session(bus_log: list, pipeline: list, query: str, results: dict) -> str:
    ts   = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(LOGS_DIR, f"session_{ts}.json")
    payload = {
        "timestamp": ts,
        "query": query,
        "pipeline": pipeline,
        "results": results,
        "message_bus": bus_log,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return path


def list_sessions() -> list:
    sessions = []
    for f in sorted(os.listdir(LOGS_DIR), reverse=True):
        if f.endswith(".json"):
            path = os.path.join(LOGS_DIR, f)
            try:
                with open(path) as fp:
                    d = json.load(fp)
                sessions.append({
                    "file": f,
                    "path": path,
                    "timestamp": d.get("timestamp", ""),
                    "query": d.get("query", "")[:60],
                    "pipeline": d.get("pipeline", []),
                })
            except Exception:
                pass
    return sessions


def load_session(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)
