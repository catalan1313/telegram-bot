import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("8496397711:AAFqQBDyC-Q-ILGmZu9Cvicr-tEqqIQnrM0")
ADMIN_ID = int(os.getenv("8087249255"))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام 👋\nپیام یا عکس خودت رو ارسال کن."
    )


async def user_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg = update.message

    header = (
        "📩 پیام جدید\n"
        f"👤 {user.full_name}\n"
        f"🆔 {user.id}"
    )

    if msg.text:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"{header}\n\n{msg.text}"
        )

    elif msg.photo:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=msg.photo[-1].file_id,
            caption=f"{header}\n\n{msg.caption or ''}"
        )


async def admin_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    if not update.message.reply_to_message:
        return

    replied = update.message.reply_to_message
    user_id = None

    for line in (replied.text or replied.caption or "").split("\n"):
        if line.startswith("🆔"):
            user_id = int(line.replace("🆔", "").strip())
            break

    if not user_id:
        return

    if update.message.text:
        await context.bot.send_message(
            chat_id=user_id,
            text=f"✉️ پاسخ ادمین:\n{update.message.text}"
        )

    elif update.message.photo:
        await context.bot.send_photo(
            chat_id=user_id,
            photo=update.message.photo[-1].file_id,
            caption=update.message.caption or "✉️ پاسخ ادمین"
        )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(
            filters.REPLY & filters.User(ADMIN_ID),
            admin_reply
        )
    )

    app.add_handler(
        MessageHandler(
            filters.ALL & ~filters.COMMAND & ~filters.User(ADMIN_ID),
            user_message
        )
    )

    app.run_polling()


if __name__ == "__main__":
    main()