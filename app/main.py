from __future__ import annotations

import logging
from datetime import datetime

import pytz

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ContextTypes
from telegram.error import TimedOut, NetworkError

from app.ai.jarvis_ai import JarvisAI
from app.ai.tools import AIMessage, build_text_messages
from app.config.settings import Settings
from app.storage.memory import InMemoryConversation


logger = logging.getLogger("jarvis.app")


class JarvisBot:
    def __init__(self, ai: JarvisAI, settings: Settings) -> None:
        self.ai = ai
        self.memory = InMemoryConversation(max_turns=40)
        self.settings = settings

    async def _send_typing(
        self, context: ContextTypes.DEFAULT_TYPE, chat_id: int
    ) -> None:
        try:
            await context.bot.send_chat_action(
                chat_id=chat_id, action=ChatAction.TYPING
            )
        except (TimedOut, NetworkError):
            # Ignore transient network issues for typing indicator
            pass

    async def handle_text(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if not update.message or not update.message.text:
            return

        user_text = update.message.text
        self.memory.add("user", user_text)

        # show typing briefly (best-effort)
        await self._send_typing(context, update.effective_chat.id)

        history_msgs = [
            AIMessage(role=t.role, content=t.content)
            for t in self.memory.to_ai_messages()
        ]
        tg_name = (
            (update.effective_user.full_name or update.effective_user.first_name)
            if update.effective_user
            else None
        )
        messages = build_text_messages(
            user_text,
            history_msgs,
            self.settings,
            datetime.now(pytz.timezone(self.settings.timezone)),
            user_name_override=tg_name,
        )
        reply_text = await self.ai.chat_text(messages)

        self.memory.add("assistant", reply_text)
        await update.message.reply_text(reply_text)

    async def handle_photo(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if not update.message or not update.message.photo:
            return

        caption = update.message.caption or "Describe this image"
        self.memory.add("user", f"[photo] {caption}")

        await self._send_typing(context, update.effective_chat.id)

        # largest resolution is the last item
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        # Download as bytes; some bots can't use get_url reliably
        bio = await file.download_as_bytearray()

        history_msgs = [
            AIMessage(role=t.role, content=t.content)
            for t in self.memory.to_ai_messages()
        ]
        tg_name = (
            (update.effective_user.full_name or update.effective_user.first_name)
            if update.effective_user
            else None
        )
        messages = build_text_messages(
            caption,
            history_msgs,
            self.settings,
            datetime.now(pytz.timezone(self.settings.timezone)),
            user_name_override=tg_name,
        )
        reply_text = await self.ai.chat_with_image(messages, image_bytes=bytes(bio))

        self.memory.add("assistant", reply_text)
        await update.message.reply_text(reply_text)
