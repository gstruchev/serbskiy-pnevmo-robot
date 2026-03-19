"""
Bot entry point — wires up all handlers and starts polling.

Also runs a lightweight health-check HTTP server so Docker / UptimeRobot
can verify the bot process is alive.

Usage:
    python bot/main.py          (Docker CMD)
    python -m bot.main          (local dev)
"""
import asyncio
import logging
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread

# Ensure project root is on sys.path so all packages resolve
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from telegram import BotCommand, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from bot.config import TELEGRAM_BOT_TOKEN, BOT_COMMANDS, LOG_DIR, LOG_FILE, HEALTH_PORT
from handlers.command_handler import (
    start,
    language_command,
    settings_command,
    help_command,
    menu_callback,
    source_lang_callback,
    target_lang_callback,
)
from handlers.message_handler import handle_message


# ── Logging ───────────────────────────────────────────────────────────

def _setup_logging() -> None:
    """Configure logging to both console and file."""
    os.makedirs(LOG_DIR, exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    # Console handler
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    root_logger.addHandler(console)

    # File handler — persisted via Docker volume
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(fmt)
    root_logger.addHandler(file_handler)

    # Silence noisy HTTP logs
    logging.getLogger("httpx").setLevel(logging.WARNING)


_setup_logging()
logger = logging.getLogger(__name__)


# ── Health endpoint ───────────────────────────────────────────────────

class _HealthHandler(BaseHTTPRequestHandler):
    """Minimal HTTP handler — returns {"status":"ok"} on any GET."""

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"status":"ok"}')

    def log_message(self, format, *args):
        """Suppress default stderr logging for health checks."""
        pass


def _start_health_server() -> None:
    """Run a lightweight HTTP server in a daemon thread."""
    server = HTTPServer(("0.0.0.0", HEALTH_PORT), _HealthHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    logger.info("Health endpoint listening on port %d", HEALTH_PORT)


# ── Bot setup ─────────────────────────────────────────────────────────

async def post_init(application: Application) -> None:
    """Register bot commands in Telegram's menu after startup."""
    commands = [BotCommand(cmd, desc) for cmd, desc in BOT_COMMANDS]
    await application.bot.set_my_commands(commands)
    logger.info("Registered %d bot commands with Telegram", len(commands))


def main() -> None:
    """Build the application, register handlers, start polling."""
    _start_health_server()

    application = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    # Commands
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("language", language_command))
    application.add_handler(CommandHandler("settings", settings_command))
    application.add_handler(CommandHandler("help", help_command))

    # Callback queries — order matters: most specific patterns first
    application.add_handler(CallbackQueryHandler(menu_callback, pattern=r"^menu:"))
    application.add_handler(CallbackQueryHandler(source_lang_callback, pattern=r"^src:"))
    application.add_handler(CallbackQueryHandler(target_lang_callback, pattern=r"^tgt:"))

    # Message handlers — text and photos (must be last)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(MessageHandler(filters.PHOTO, handle_message))

    logger.info("Bot started — polling for updates…")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
