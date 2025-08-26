from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8314573693:AAE4Xgo1OkrHK0yavvmK0_hcy5AlEptThJA"

# In-memory user registry { "username": user_id }
registered_users = {}
# Who wants to share location with whom
share_targets = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to the Locator Bot!\n\n"
        "✅ Use /register <name> to register yourself.\n"
        "✅ Use /share <friend_name> to share your location.\n"
        "✅ Ask your friend to register too!"
    )

async def register(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Register a user with a chosen name"""
    if len(context.args) == 0:
        await update.message.reply_text("❌ Please provide a name. Example: /register John")
        return

    name = context.args[0].lower()
    user_id = update.message.from_user.id

    registered_users[name] = user_id
    await update.message.reply_text(f"✅ You are now registered as '{name}'.")

async def share(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set up location sharing with a registered friend"""
    if len(context.args) == 0:
        await update.message.reply_text("❌ You must provide your friend's registered name.")
        return

    friend_name = context.args[0].lower()
    friend_id = registered_users.get(friend_name)

    if not friend_id:
        await update.message.reply_text("⚠️ Friend not found. Ask them to /register first.")
        return

    user_id = update.message.from_user.id
    share_targets[user_id] = friend_id

    button = [[KeyboardButton("📍 Share Live Location", request_location=True)]]
    reply_markup = ReplyKeyboardMarkup(button, one_time_keyboard=True, resize_keyboard=True)

    await update.message.reply_text(f"✅ Sharing location with '{friend_name}'. Please send location:", reply_markup=reply_markup)

async def location_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Forward location to the target user"""
    user_id = update.message.from_user.id
    target_id = share_targets.get(user_id)

    if target_id:
        loc = update.message.location
        await context.bot.send_location(
            chat_id=target_id,
            latitude=loc.latitude,
            longitude=loc.longitude
        )
        await update.message.reply_text("📤 Location sent to your friend!")
    else:
        await update.message.reply_text("⚠️ No sharing setup. Use /share <friend_name> first.")

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("register", register))
    app.add_handler(CommandHandler("share", share))
    app.add_handler(MessageHandler(filters.LOCATION, location_handler))

    app.run_polling()

if __name__== "__main__":
    main()