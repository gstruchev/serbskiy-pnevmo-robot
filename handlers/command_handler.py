"""
Command handlers — /start, /language, /settings, /help and inline-keyboard callbacks.

Flow:
  /start → main menu
  🌍 Choose language → source language keyboard → target language keyboard → ready
  ⚙️ Settings → show current language pair
  /help → usage instructions
"""
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from bot.config import LANGUAGES
from storage.user_settings import get_settings, set_languages

logger = logging.getLogger(__name__)


# ── Keyboard builders ────────────────────────────────────────────────

def _main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🌍 Choose translation language", callback_data="menu:language")],
        [InlineKeyboardButton("⚙️ Settings", callback_data="menu:settings")],
    ])


def _language_keyboard(prefix: str) -> InlineKeyboardMarkup:
    """Build a language-selection grid. *prefix* is 'src' or 'tgt'."""
    buttons = [
        InlineKeyboardButton(f"{flag} {name}", callback_data=f"{prefix}:{code}")
        for code, (flag, name) in LANGUAGES.items()
    ]
    # Arrange in rows of 2
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    return InlineKeyboardMarkup(rows)


# ── Command handlers ─────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send greeting and main menu."""
    await update.message.reply_text(
        "👋 Welcome to the AI Translator Bot!\n\n"
        "Send text or an image containing text to translate.\n\n"
        "Choose an action:",
        reply_markup=_main_menu_keyboard(),
    )


async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Shortcut /language command — jump straight to source selection."""
    await update.message.reply_text(
        "Select the *source* language:",
        parse_mode="Markdown",
        reply_markup=_language_keyboard("src"),
    )


async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the user's current language pair."""
    await _show_settings(update.effective_user.id, update, context)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Display usage instructions."""
    await update.message.reply_text(
        "📖 *How to use this bot*\n\n"
        "1️⃣ Use /language to set source and target languages.\n"
        "2️⃣ Send a text message — the bot will translate it.\n"
        "3️⃣ Send an image containing text — the bot will recognize and translate it.\n\n"
        "Use /settings to view your current language pair.",
        parse_mode="Markdown",
    )


# ── Callback-query handlers ──────────────────────────────────────────

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle main-menu button presses."""
    query = update.callback_query
    await query.answer()

    action = query.data.split(":")[1]

    if action == "language":
        await query.edit_message_text(
            "Select the *source* language:",
            parse_mode="Markdown",
            reply_markup=_language_keyboard("src"),
        )
    elif action == "settings":
        await _show_settings(update.effective_user.id, update, context, edit=True)


async def source_lang_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """User picked a source language — store it temporarily, show target picker."""
    query = update.callback_query
    await query.answer()

    lang_code = query.data.split(":")[1]
    # Stash chosen source lang in user_data until target is picked
    context.user_data["pending_src"] = lang_code

    flag, name = LANGUAGES[lang_code]
    await query.edit_message_text(
        f"Source language: {flag} {name}\n\n"
        "Now select the *target* language:",
        parse_mode="Markdown",
        reply_markup=_language_keyboard("tgt"),
    )


async def target_lang_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """User picked a target language — save both to DB, confirm."""
    query = update.callback_query
    await query.answer()

    tgt_code = query.data.split(":")[1]
    src_code = context.user_data.pop("pending_src", "en")

    user_id = update.effective_user.id
    set_languages(user_id, src_code, tgt_code)

    src_flag, src_name = LANGUAGES[src_code]
    tgt_flag, tgt_name = LANGUAGES[tgt_code]

    await query.edit_message_text(
        f"✅ Languages set!\n\n"
        f"{src_flag} {src_name} → {tgt_flag} {tgt_name}\n\n"
        "Now send text or an image — I'll translate it.",
    )


# ── Helpers ───────────────────────────────────────────────────────────

async def _show_settings(user_id: int, update: Update,
                         context: ContextTypes.DEFAULT_TYPE,
                         edit: bool = False) -> None:
    """Format and send/edit the current settings message."""
    settings = get_settings(user_id)

    if settings is None:
        text = "⚠️ Languages not set yet.\nUse /language to configure."
    else:
        src = settings["source_language"]
        tgt = settings["target_language"]
        src_flag, src_name = LANGUAGES.get(src, ("", src))
        tgt_flag, tgt_name = LANGUAGES.get(tgt, ("", tgt))
        text = (
            f"🔧 Current settings:\n\n"
            f"Source language: {src_flag} {src_name}\n"
            f"Target language: {tgt_flag} {tgt_name}\n\n"
            "Use /language to change."
        )

    if edit:
        await update.callback_query.edit_message_text(text)
    else:
        await update.message.reply_text(text)
