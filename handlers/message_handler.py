"""
Message handler — translates text and processes images with OCR.

Routes messages by type via the message router:
  text  → TextProcessor → translation
  photo → ImageProcessor → OCR + translation
"""
import logging

from telegram import Update
from telegram.ext import ContextTypes

from router.message_router import route, is_supported
from processors.text_processor import process as process_text
from processors.image_processor import process as process_image, ImageTooLargeError, EmptyOCRError
from storage.user_settings import get_settings
from bot.config import LANGUAGES

logger = logging.getLogger(__name__)

# User-friendly labels for unsupported message types
_UNSUPPORTED_LABELS = {
    "document": "documents",
    "voice": "voice messages",
    "unknown": "this message type",
}


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Route incoming message: translate text or OCR-process photos."""
    message = update.message
    msg_type = route(message)

    if not is_supported(msg_type):
        label = _UNSUPPORTED_LABELS.get(msg_type, _UNSUPPORTED_LABELS["unknown"])
        await message.reply_text(f"⚠️ Sorry, {label} are not supported yet.")
        return

    user_id = update.effective_user.id
    settings = get_settings(user_id)

    if settings is None:
        await message.reply_text(
            "⚠️ Please set your translation languages first.\n"
            "Use /language or /start."
        )
        return

    src_lang = settings["source_language"]
    tgt_lang = settings["target_language"]

    # Resolve full language names — AI handles names better than codes
    src_name = LANGUAGES.get(src_lang, ("", src_lang))[1]
    tgt_name = LANGUAGES.get(tgt_lang, ("", tgt_lang))[1]

    if msg_type == "text":
        await _handle_text(message, src_name, tgt_name, user_id)
    elif msg_type == "photo":
        await _handle_photo(message, src_lang, tgt_name, user_id)


async def _handle_text(message, src_name: str, tgt_name: str, user_id: int) -> None:
    """Translate a plain text message."""
    try:
        translated = process_text(message.text, src_name, tgt_name)
        await message.reply_text(translated)
    except Exception as exc:
        logger.error("Translation failed for user %s: %s", user_id, exc)
        await message.reply_text("❌ Translation error. Please try again.")


async def _handle_photo(message, src_lang: str, tgt_name: str, user_id: int) -> None:
    """Extract text from photo via OCR and translate it."""
    try:
        # Get the highest-resolution photo (last in the array)
        photo = message.photo[-1]
        photo_file = await photo.get_file()

        result = await process_image(photo_file, src_lang, tgt_name)
        await message.reply_text(result)
    except ImageTooLargeError as exc:
        await message.reply_text(f"⚠️ {exc}")
    except EmptyOCRError:
        await message.reply_text("⚠️ No text was detected in this image.")
    except Exception as exc:
        logger.error("Image processing failed for user %s: %s", user_id, exc)
        await message.reply_text("❌ Image processing error. Please try again.")
