"""
Two-stage OCR service.

Stage 1: Tesseract extracts raw text from the image (free, local).
Stage 2: OpenAI corrects OCR errors and translates in one call (cheap).
"""
import logging
from io import BytesIO

import pytesseract
from PIL import Image
from openai import OpenAI

from bot.config import OPENAI_API_KEY, OPENAI_MODEL, OCR_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

_client = OpenAI(api_key=OPENAI_API_KEY)


def extract_text(image_bytes: bytes, tesseract_lang: str = "eng") -> str:
    """Stage 1 — extract raw text from image via Tesseract with language hint."""
    image = Image.open(BytesIO(image_bytes))
    raw_text = pytesseract.image_to_string(image, lang=tesseract_lang)
    return raw_text.strip()


def correct_and_translate(raw_text: str, target_language: str) -> str:
    """Stage 2 — fix OCR errors and translate via OpenAI in one call."""
    user_prompt = (
        f"Target language: {target_language}\n\n"
        f"OCR text:\n{raw_text}"
    )

    try:
        response = _client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": OCR_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=2048,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        logger.error("OCR correction/translation API error: %s", exc)
        raise
