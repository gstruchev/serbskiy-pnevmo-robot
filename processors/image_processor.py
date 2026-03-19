"""
Image processor — downloads photo, validates it, runs OCR pipeline.

Returns the formatted OCR + translation result string.
"""
import logging

from bot.config import MAX_IMAGE_SIZE, TESSERACT_LANG_MAP
from services.ocr_service import extract_text, correct_and_translate

logger = logging.getLogger(__name__)


class ImageTooLargeError(Exception):
    """Raised when the image exceeds MAX_IMAGE_SIZE."""


class EmptyOCRError(Exception):
    """Raised when Tesseract finds no text in the image."""


async def process(photo_file, source_lang: str, target_language: str) -> str:
    """
    Download photo, extract text via OCR, correct + translate via AI.

    *photo_file* is a telegram.File object (already fetched via get_file).
    *source_lang* is the language code (e.g. 'sr') for Tesseract hints.
    Returns the formatted response string for the user.
    """
    # Validate file size before downloading full content
    if photo_file.file_size and photo_file.file_size > MAX_IMAGE_SIZE:
        raise ImageTooLargeError(
            f"Image file is too large. Maximum allowed size is "
            f"{MAX_IMAGE_SIZE // (1024 * 1024)} MB."
        )

    image_bytes = await photo_file.download_as_bytearray()

    # Resolve Tesseract language code from source language setting
    tesseract_lang = TESSERACT_LANG_MAP.get(source_lang, "eng")

    # Stage 1: local Tesseract OCR with language hint
    raw_text = extract_text(bytes(image_bytes), tesseract_lang)

    if not raw_text:
        raise EmptyOCRError("No text was detected in this image.")

    logger.info("OCR extracted %d characters (lang=%s)", len(raw_text), tesseract_lang)

    # Stage 2: AI correction + translation (single API call)
    result = correct_and_translate(raw_text, target_language)
    return result
