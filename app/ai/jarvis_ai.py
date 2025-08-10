from __future__ import annotations

import base64
from typing import List, Optional

from openai import OpenAI


class JarvisAI:
    def __init__(self, api_key: str, model: str) -> None:
        self.client = OpenAI(api_key=api_key)
        self.model = model

    async def chat_text(self, messages: List[dict]) -> str:
        # messages: list of {role: system|user|assistant, content: str}
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.6,
        )
        return resp.choices[0].message.content or ""

    async def chat_with_image_url(self, messages: List[dict], image_url: str) -> str:
        merged_messages: List[dict] = []
        for m in messages:
            if m.get("role") == "user":
                merged_messages.append(
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": m.get("content", "")},
                            {"type": "image_url", "image_url": {"url": image_url}},
                        ],
                    }
                )
            else:
                merged_messages.append(m)

        resp = self.client.chat.completions.create(
            model=self.model,
            messages=merged_messages,
            temperature=0.6,
        )
        return resp.choices[0].message.content or ""

    async def chat_with_image(
        self, messages: List[dict], image_bytes: bytes, mime_type: str = "image/jpeg"
    ) -> str:
        # Convert image to data URL so OpenAI can access it directly
        b64 = base64.b64encode(image_bytes).decode("utf-8")
        data_url = f"data:{mime_type};base64,{b64}"

        merged_messages: List[dict] = []
        for m in messages:
            if m.get("role") == "user":
                merged_messages.append(
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": m.get("content", "")},
                            {"type": "image_url", "image_url": {"url": data_url}},
                        ],
                    }
                )
            else:
                merged_messages.append(m)

        resp = self.client.chat.completions.create(
            model=self.model,
            messages=merged_messages,
            temperature=0.6,
        )
        return resp.choices[0].message.content or ""
