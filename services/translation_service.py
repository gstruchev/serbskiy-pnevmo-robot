"""
AI translation service — wraps OpenAI Chat Completions API.

Returns only the translated text, adapting style (formal/informal)
based on the system prompt defined in config.
"""
import logging
from openai import OpenAI

from bot.config import OPENAI_API_KEY, OPENAI_MODEL, SYSTEM_PROMPT

logger = logging.getLogger(__name__)

_client = OpenAI(api_key=OPENAI_API_KEY)


def translate(text: str, source_language: str, target_language: str) -> str:
    """Translate *text* from source_language to target_language via OpenAI."""
    user_prompt = (
        f"Source language: {source_language}\n"
        f"Target language: {target_language}\n\n"
        f"Text:\n{text}"
    )

    try:
        response = _client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,  # low temperature for consistent translations
            max_tokens=2048,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        logger.error("Translation API error: %s", exc)
        raise
