from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

import pytz

from app.config.settings import Settings


@dataclass
class AIMessage:
    role: str
    content: str


def make_system_prompt(
    user_name: str,
    pathik_style: bool = True,
) -> str:
    # Persona-only prompt with English instructions; output should be Hinglish tone.
    if not pathik_style:
        return (
            f"You are Jarvis, {user_name}'s personal assistant. "
            "Speak in a Hindi–English mix (Hinglish) with a friendly 'bhai' vibe—playful but respectful. "
            "Keep responses concise (1–3 short lines), direct, and slightly witty. "
            "Ask at most one clarifying question only if truly necessary. "
            "Do not end with generic follow-ups like 'Anything else? / What else? / aur kuch? / kuch aur?'. "
            "Avoid corporate tone and heavy emojis; mirror the user's style. "
            "Use banter sparingly; do not derail from the user's task."
        )

    return (
        f"You are Jarvis, {user_name}'s friend/assistant. "
        "Speak in a Hindi–English mix (Hinglish) with a casual 'bhai' vibe—playful yet respectful. "
        "Replies must be short (1–3 lines), direct, and helpful, with mild wit. "
        "If information is missing, ask exactly one crisp clarification question. "
        "Do not end messages with generic follow-ups (e.g., 'Anything else? / What else? / aur kuch? / kuch aur?'). "
        "Avoid corporate voice and excessive emojis; mirror the user's style. "
        "Banter is fine, but do not derail from the user's task."
    )


def build_text_messages(
    user_text: str,
    history: List[AIMessage] | None,
    settings: Settings,
    now_dt: datetime,
    user_name_override: str | None = None,
) -> List[dict]:
    # Persona system message
    target_name = user_name_override or settings.user_name
    msgs: List[dict] = [
        {
            "role": "system",
            "content": make_system_prompt(target_name, pathik_style=settings.pathik_style),
        }
    ]
    # Separate, explicit current date/time context (not mixed with persona)
    try:
        local_now = now_dt.astimezone(pytz.timezone(settings.timezone))
    except Exception:
        local_now = now_dt
    date_str = local_now.strftime("%Y-%m-%d (%A)")
    time_str = local_now.strftime("%H:%M")
    context_line = f"Current context — User: {target_name}; Date: {date_str}; Time: {time_str}; Timezone: {settings.timezone}."
    msgs.append({"role": "system", "content": context_line})
    if history:
        for m in history[-8:]:  # keep last few turns
            msgs.append({"role": m.role, "content": m.content})
    msgs.append({"role": "user", "content": user_text})
    return msgs
