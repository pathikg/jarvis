from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, List


@dataclass
class Turn:
    role: str  # "user" or "assistant"
    content: str


class InMemoryConversation:
    def __init__(self, max_turns: int = 20) -> None:
        self.turns: Deque[Turn] = deque(maxlen=max_turns)

    def add(self, role: str, content: str) -> None:
        self.turns.append(Turn(role=role, content=content))

    def to_ai_messages(self) -> List[Turn]:
        return list(self.turns)
