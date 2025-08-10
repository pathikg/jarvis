import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.error import TimedOut, NetworkError
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from app.config.settings import Settings
from app.ai.jarvis_ai import JarvisAI
from app.main import JarvisBot


# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("jarvis.echo")


def load_env() -> None:
    load_dotenv()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_first = update.effective_user.first_name if update.effective_user else "bhai"
    try:
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id, action=ChatAction.TYPING
        )
    except (TimedOut, NetworkError):
        pass
    await update.message.reply_text(
        f"Jarvis online. Kya scene hai, {user_first}? Bolo."
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Main abhi echo bot hoon. Jo bolega wohi wapas.\n"
        "Commands:\n"
        "/start - greet\n"
        "/help - yeh wali madad\n"
    )
    await update.message.reply_text(text)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await context.user_data["jarvis"].handle_text(update, context)


def build_app(token: str) -> Application:
    return ApplicationBuilder().token(token).build()


def main() -> None:
    load_env()
    settings = Settings.from_env()
    app = build_app(settings.telegram_bot_token)

    # initialize AI and jarvis per application (store in bot_data/user_data as needed)
    ai = JarvisAI(api_key=settings.openai_api_key, model=settings.openai_model)

    # Provide a per-user Jarvis instance on first message via a simple init in a chat
    async def ensure_jarvis_context(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if "jarvis" not in context.user_data:
            context.user_data["jarvis"] = JarvisBot(ai, settings)

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))

    # Text and photo handlers
    async def text_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await ensure_jarvis_context(update, context)
        await handle_text(update, context)

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_entry))

    async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await ensure_jarvis_context(update, context)
        await context.user_data["jarvis"].handle_photo(update, context)

    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

    # Global error handler to prevent crashes on network hiccups
    async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        logger.exception("Handler error", exc_info=context.error)

    app.add_error_handler(on_error)

    logger.info("Jarvis echo bot starting (polling)...")
    # run_polling blocks until interrupted; handles init/start/idle/shutdown internally
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
