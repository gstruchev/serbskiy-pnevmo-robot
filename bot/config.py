"""
Bot configuration — loads env vars and defines constants.
"""
import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]

# OpenAI model — gpt-4o-mini keeps costs under $5/mo for light usage
OPENAI_MODEL = "gpt-4o-mini"

# Translation system prompt — instructs the model to adapt style to context
SYSTEM_PROMPT = (
    "You are a translation engine.\n"
    "Translate the text to the requested language.\n"
    "Rules:\n"
    "- Detect whether the text is formal (documents, official) or informal (chat, dialogue).\n"
    "- Translate formal text literally and precisely.\n"
    "- Translate informal text naturally, preserving tone.\n"
    "- Return ONLY the translated text, nothing else."
)

# OCR correction + translation prompt — single AI call for cost efficiency
OCR_SYSTEM_PROMPT = (
    "You receive text extracted by OCR, which may contain recognition errors.\n"
    "Your task:\n"
    "1. Correct any OCR mistakes (broken characters, wrong letters, garbled words).\n"
    "2. Translate the corrected text to the requested target language.\n"
    "Rules:\n"
    "- Detect whether the text is formal or informal and adjust style.\n"
    "- Return your response in exactly this format:\n"
    "Recognized text:\n<corrected text>\n\n"
    "Translation:\n<translated text>"
)

# Image processing limits
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}

# Logging — writes to data/logs/ (persisted via Docker volume)
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "logs")
LOG_FILE = os.path.join(LOG_DIR, "bot.log")

# Health check HTTP server port (internal, not exposed to internet)
HEALTH_PORT = int(os.environ.get("HEALTH_PORT", "8080"))

# Supported languages: code → (flag, display name)
LANGUAGES = {
    "ru": ("🇷🇺", "Русский"),
    "sr": ("🇷🇸", "Српски"),
    "en": ("🇬🇧", "English"),
    "de": ("🇩🇪", "Deutsch"),
    "fr": ("🇫🇷", "Français"),
}

# Our language code → Tesseract language code(s)
# Serbian uses both Cyrillic and Latin, so we pass both to Tesseract
TESSERACT_LANG_MAP = {
    "ru": "rus",
    "sr": "srp+srp_latn",
    "en": "eng",
    "de": "deu",
    "fr": "fra",
}

# Telegram command menu — registered via setMyCommands on startup
BOT_COMMANDS = [
    ("start", "Start the bot"),
    ("language", "Change translation languages"),
    ("settings", "View current settings"),
    ("help", "How to use this bot"),
]
