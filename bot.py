import os
import logging
import tempfile
import sys
from datetime import datetime
from gtts import gTTS
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", 
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Language options
LANGUAGES = {
    'en': 'English',
    'es': 'Spanish',
    'fr': 'French',
    'de': 'German',
    'it': 'Italian',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'ja': 'Japanese',
    'ko': 'Korean',
    'zh': 'Chinese (Mandarin)',
    'ar': 'Arabic',
    'hi': 'Hindi'
}

# Voice speed options
SPEED_OPTIONS = {
    'normal': 'Normal Speed',
    'slow': 'Slow Speed',
    'fast': 'Fast Speed (Experimental)'
}

# User preferences
user_preferences = {}

def get_token():
    """Get token from environment variables"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if token and token not in ["YOUR_BOT_TOKEN_HERE", "your_bot_token_here", ""]:
        return token
    
    token = os.getenv('BOT_TOKEN')
    if token and token not in ["YOUR_BOT_TOKEN_HERE", ""]:
        return token
    
    token = os.getenv('TELEGRAM_TOKEN')
    if token and token not in ["YOUR_BOT_TOKEN_HERE", ""]:
        return token
    
    return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when /start is issued."""
    user = update.effective_user
    current_time = datetime.now().strftime("%I:%M %p")
    
    await update.message.reply_text(
        f"🎙️ Welcome to DailyDrop021bot, {user.first_name}! 👋\n\n"
        f"🕐 Current time: {current_time}\n\n"
        "I'm your advanced Text-to-Speech bot. Send me any text and I'll convert it to speech!\n\n"
        "📝 Commands:\n"
        "/start - Show this message\n"
        "/lang - Change language\n"
        "/speed - Change speech speed\n"
        "/help - Get help\n"
        "/about - About this bot\n"
        "/stats - Your usage statistics\n\n"
        "🌍 Just send me any text and I'll reply with an audio file!\n"
        "💡 Tip: Use /lang to change language and /speed for voice speed!"
    )

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send about information."""
    await update.message.reply_text(
        "🤖 About DailyDrop021bot\n\n"
        "🎯 Purpose: Advanced text-to-speech conversion\n"
        "🌐 Languages: 12+ languages supported\n"
        "⚡ Features: Speed control, high quality audio\n"
        "🔧 Technology: Python + Google TTS\n"
        "📅 Created: 2026\n\n"
        "💡 Perfect for:\n"
        "• Learning pronunciation\n"
        "• Creating voice notes\n"
        "• Accessibility\n"
        "• Language practice\n"
        "• Audiobook creation\n\n"
        "🌟 Made with ❤️ for the Telegram community"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a help message."""
    await update.message.reply_text(
        "🎙️ DailyDrop021bot Help\n\n"
        "📖 How to use:\n"
        "1. Send me any text message\n"
        "2. I'll convert it to speech\n"
        "3. You'll receive an audio file\n\n"
        "🌐 Commands:\n"
        "/start - Welcome message\n"
        "/help - This help menu\n"
        "/lang - Change language\n"
        "/speed - Change speech speed\n"
        "/about - About this bot\n"
        "/stats - Your usage statistics\n\n"
        "🗣️ Supported languages:\n"
        "English, Spanish, French, German, Italian, Portuguese, Russian, Japanese, Korean, Chinese, Arabic, Hindi\n\n"
        "🎚️ Speed options:\n"
        "• Normal (Recommended)\n"
        "• Slow (For learning)\n"
        "• Fast (Experimental)\n\n"
        "💡 Tip: Use /lang and /speed to customize your experience!"
    )

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show user statistics."""
    user_id = update.effective_user.id
    user_data = user_preferences.get(user_id, {})
    
    # Get stats or defaults
    total_conversions = user_data.get('total_conversions', 0)
    total_chars = user_data.get('total_chars', 0)
    preferred_lang = user_data.get('lang', 'en')
    preferred_speed = user_data.get('speed', 'normal')
    
    await update.message.reply_text(
        f"📊 Your Statistics\n\n"
        f"🎯 Total conversions: {total_conversions}\n"
        f"📝 Total characters: {total_chars}\n"
        f"🌐 Preferred language: {LANGUAGES.get(preferred_lang, 'English')}\n"
        f"🎚️ Preferred speed: {SPEED_OPTIONS.get(preferred_speed, 'Normal')}\n\n"
        f"Keep using the bot to improve your stats! 💪"
    )

async def speed_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show speed selection menu."""
    keyboard = []
    for speed, name in SPEED_OPTIONS.items():
        keyboard.append([InlineKeyboardButton(name, callback_data=f"speed_{speed}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "🎚️ Select your preferred speech speed:",
        reply_markup=reply_markup
    )

async def language_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show language selection menu."""
    keyboard = []
    row = []
    for i, (code, name) in enumerate(LANGUAGES.items()):
        row.append(InlineKeyboardButton(name, callback_data=f"lang_{code}"))
        if len(row) == 3:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "🌐 Select your preferred language:",
        reply_markup=reply_markup
    )

async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle language selection callback."""
    query = update.callback_query
    await query.answer()
    
    lang_code = query.data.replace("lang_", "")
    user_id = query.from_user.id
    
    if user_id not in user_preferences:
        user_preferences[user_id] = {}
    user_preferences[user_id]['lang'] = lang_code
    
    await query.edit_message_text(
        f"✅ Language set to: {LANGUAGES[lang_code]}\n\n"
        f"🎤 Now send me any text to convert to speech!"
    )

async def speed_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle speed selection callback."""
    query = update.callback_query
    await query.answer()
    
    speed = query.data.replace("speed_", "")
    user_id = query.from_user.id
    
    if user_id not in user_preferences:
        user_preferences[user_id] = {}
    user_preferences[user_id]['speed'] = speed
    
    await query.edit_message_text(
        f"✅ Speed set to: {SPEED_OPTIONS[speed]}\n\n"
        f"🎤 Now send me any text to convert to speech!"
    )

async def text_to_speech(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Convert text to speech and send audio."""
    user_id = update.effective_user.id
    text = update.message.text
    
    # Check if text is too long
    if len(text) > 5000:
        await update.message.reply_text(
            "⚠️ Text is too long! Please send text under 5000 characters."
        )
        return
    
    # Get user preferences
    user_data = user_preferences.get(user_id, {})
    lang = user_data.get('lang', 'en')
    speed = user_data.get('speed', 'normal')
    
    # Update stats
    user_data['total_conversions'] = user_data.get('total_conversions', 0) + 1
    user_data['total_chars'] = user_data.get('total_chars', 0) + len(text)
    user_preferences[user_id] = user_data
    
    # Send typing action
    await update.message.chat.send_action(action="record_voice")
    
    try:
        # Create temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
            temp_path = tmp_file.name
        
        # Convert text to speech with speed option
        slow = (speed == 'slow')
        # Note: gTTS doesn't support 'fast' directly, so we use slow=False for normal and fast
        # For 'fast', we just use normal speed but could add post-processing in the future
        
        tts = gTTS(text=text, lang=lang, slow=slow)
        tts.save(temp_path)
        
        # Prepare caption
        speed_label = "Normal"
        if speed == 'slow':
            speed_label = "Slow"
        elif speed == 'fast':
            speed_label = "Fast"
        
        # Send audio file
        with open(temp_path, 'rb') as audio_file:
            await update.message.reply_audio(
                audio=audio_file,
                caption=f"🔊 Text-to-Speech\n"
                       f"🌐 Language: {LANGUAGES[lang]}\n"
                       f"🎚️ Speed: {speed_label}\n"
                       f"📝 Text: {text[:50]}{'...' if len(text) > 50 else ''}",
                title="TTS Audio",
                performer="DailyDrop021bot"
            )
        
        # Clean up temp file
        os.unlink(temp_path)
        
    except Exception as e:
        logger.error(f"Error in text_to_speech: {e}")
        await update.message.reply_text(
            "❌ Sorry, an error occurred while converting text to speech. Please try again."
        )

async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle voice messages."""
    await update.message.reply_text(
        "🎤 I can only convert text messages to speech.\n"
        "Please send me a text message instead!"
    )

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors."""
    logger.error(f"Update {update} caused error {context.error}")
    try:
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "⚠️ An error occurred. Please try again later."
            )
    except:
        pass

def main() -> None:
    """Start the bot."""
    logger.info("🎙️ DailyDrop021bot Starting...")
    logger.info("🔍 Looking for bot token...")
    
    # Get token
    token = get_token()
    
    if not token:
        logger.error("❌ No valid token found!")
        logger.info("Please set TELEGRAM_BOT_TOKEN in Railway environment variables")
        logger.info("Go to: Railway Dashboard -> Your Project -> Variables -> Add Variable")
        sys.exit(1)
    
    logger.info(f"✅ Token found! Token starts with: {token[:10]}...")
    logger.info("🚀 Starting DailyDrop021bot...")
    
    try:
        # Create application
        application = Application.builder().token(token).build()
        
        # Add command handlers
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("about", about_command))
        application.add_handler(CommandHandler("lang", language_menu))
        application.add_handler(CommandHandler("speed", speed_menu))
        application.add_handler(CommandHandler("stats", stats_command))
        
        # Add callback query handlers
        application.add_handler(CallbackQueryHandler(language_callback, pattern="^lang_"))
        application.add_handler(CallbackQueryHandler(speed_callback, pattern="^speed_"))
        
        # Add message handlers
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_to_speech))
        application.add_handler(MessageHandler(filters.VOICE, voice_handler))
        
        # Add error handler
        application.add_error_handler(error_handler)
        
        logger.info("✅ DailyDrop021bot is running and ready!")
        logger.info("🎯 Bot Username: @DailyDrop021bot")
        logger.info(f"📅 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Run the bot
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
