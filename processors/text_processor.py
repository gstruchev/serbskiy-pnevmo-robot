"""
Text processor — translates a text message via the AI service.

Sits between the handler layer and the AI service layer so that
future pre/post-processing steps (e.g. sanitisation, caching)
can be added without touching handlers or services.
"""
from services.translation_service import translate


def process(text: str, source_language: str, target_language: str) -> str:
    """Run the text through the translation pipeline and return the result."""
    return translate(text, source_language, target_language)
