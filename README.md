# jarvis

Minimal Telegram echo bot (Jarvis) starter.

## Setup

1) Set env var for Telegram bot token (using `.env` is supported):

```
TELEGRAM_BOT_TOKEN=your_token_here
```

2) Install dependencies (uv or pip):

- Using uv:
```
uv pip install -r requirements.txt
```

- Using pip:
```
pip install -r requirements.txt
```

## Run

```
python bot.py
```

Jarvis will start polling. Send any text to the bot; it will echo back with a timestamp.