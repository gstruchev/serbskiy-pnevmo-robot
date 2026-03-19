"""
Message router — determines the type of incoming message.

Currently only 'text' is processed; other types return an
unsupported-type marker so handlers can reply accordingly.
"""
from telegram import Message


# Extensible mapping: add new types here when OCR / document support is added
_TYPE_CHECKS = [
    ("text", lambda m: m.text is not None),
    ("photo", lambda m: bool(m.photo)),
    ("document", lambda m: m.document is not None),
    ("voice", lambda m: m.voice is not None),
]

SUPPORTED_TYPES = {"text", "photo"}


def route(message: Message) -> str:
    """Return the message type string (e.g. 'text', 'photo')."""
    for msg_type, check in _TYPE_CHECKS:
        if check(message):
            return msg_type
    return "unknown"


def is_supported(msg_type: str) -> bool:
    """Check whether the bot currently handles this message type."""
    return msg_type in SUPPORTED_TYPES
