"""
communication/message_bus.py
─────────────────────────────────────────────────────
Central Communication Layer for the Multi-Agent System.

Every inter-agent message flows through here.
Acts as a shared message bus / event log.
"""

import uuid
import datetime
from dataclasses import dataclass, field
from typing import Optional, Callable


# ─────────────────────────────────────────────
# MESSAGE TYPES
# ─────────────────────────────────────────────

class MessageType:
    TASK_DELEGATION  = "TASK_DELEGATION"   # Orchestrator → Specialist
    TASK_RESULT      = "TASK_RESULT"       # Specialist → Orchestrator
    STATUS_UPDATE    = "STATUS_UPDATE"     # Any agent → bus (broadcast)
    MEMORY_SHARE     = "MEMORY_SHARE"      # Agent shares info to shared memory
    ERROR            = "ERROR"             # Agent reports error
    SYSTEM           = "SYSTEM"            # Internal bus messages


# ─────────────────────────────────────────────
# MESSAGE DATACLASS
# ─────────────────────────────────────────────

@dataclass
class Message:
    sender:      str
    receiver:    str
    msg_type:    str
    content:     str
    task_id:     str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp:   str = field(default_factory=lambda: datetime.datetime.now().strftime("%H:%M:%S"))
    metadata:    dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "task_id":   self.task_id,
            "timestamp": self.timestamp,
            "sender":    self.sender,
            "receiver":  self.receiver,
            "type":      self.msg_type,
            "content":   self.content,
            "metadata":  self.metadata,
        }

    def __str__(self):
        return (
            f"[{self.timestamp}] [{self.msg_type}] "
            f"{self.sender} → {self.receiver} | {self.content[:120]}"
        )


# ─────────────────────────────────────────────
# MESSAGE BUS
# ─────────────────────────────────────────────

class MessageBus:
    """
    Central communication hub.
    - Routes messages between agents
    - Keeps full message history (audit log)
    - Supports subscriber callbacks (for UI live updates)
    - Shared memory store across all agents
    """

    def __init__(self):
        self._history:     list[Message] = []
        self._subscribers: list[Callable[[Message], None]] = []
        self._shared_memory: dict[str, str] = {}

    # ── Publish ──────────────────────────────

    def publish(self, message: Message) -> None:
        """Send a message through the bus."""
        self._history.append(message)
        # Notify all subscribers (UI callbacks, loggers, etc.)
        for cb in self._subscribers:
            try:
                cb(message)
            except Exception:
                pass

    def send(
        self,
        sender: str,
        receiver: str,
        msg_type: str,
        content: str,
        task_id: str = None,
        metadata: dict = None,
    ) -> Message:
        """Convenience wrapper to create + publish a message."""
        msg = Message(
            sender=sender,
            receiver=receiver,
            msg_type=msg_type,
            content=content,
            task_id=task_id or str(uuid.uuid4())[:8],
            metadata=metadata or {},
        )
        self.publish(msg)
        return msg

    # ── Subscribe ────────────────────────────

    def subscribe(self, callback: Callable[[Message], None]) -> None:
        """Register a callback that fires on every new message."""
        self._subscribers.append(callback)

    # ── History ──────────────────────────────

    def get_history(self) -> list[Message]:
        return list(self._history)

    def get_messages_for(self, agent_name: str) -> list[Message]:
        return [m for m in self._history if m.receiver == agent_name]

    def get_task_thread(self, task_id: str) -> list[Message]:
        return [m for m in self._history if m.task_id == task_id]

    def to_log(self) -> list[dict]:
        return [m.to_dict() for m in self._history]

    # ── Shared Memory ────────────────────────

    def remember(self, key: str, value: str, source_agent: str = "system") -> None:
        """Store a key-value in shared memory (visible to all agents)."""
        self._shared_memory[key] = value
        self.send(
            sender=source_agent,
            receiver="BUS",
            msg_type=MessageType.MEMORY_SHARE,
            content=f"Stored [{key}]: {value[:100]}",
            metadata={"key": key, "value": value},
        )

    def recall(self, key: str) -> Optional[str]:
        return self._shared_memory.get(key)

    def get_all_memory(self) -> dict:
        return dict(self._shared_memory)

    def clear(self) -> None:
        self._history.clear()
        self._shared_memory.clear()
