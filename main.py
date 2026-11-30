
import os
import random
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

messages = [
    "😂 ဘာလုပ်နေတာလဲဟေ့!",
    "😈 Troll Time!",
    "🤣 ဒီနေ့ ပျော်ကြရအောင်!",
    "🤖 Bot က ရောက်လာပြီ!"
]

auto_enabled = False
interval = 60
last_sent = {}

def is_admin(update):
    return update.effective_user.id == ADMIN_ID

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("😈 Troll", callback_data="troll")],
        [
            InlineKeyboardButton("▶️ Auto ON", callback_data="on"),
            InlineKeyboardButton("⏹ Auto OFF", callback_data="off")
        ],
        [InlineKeyboardButton("📊 Status", callback_data="status")]
    ]
    await update.message.reply_text(
        "😈 Troll Bot Control Panel",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def troll(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return
    await update.message.reply_text(random.choice(messages))

async def setmsg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return
    msg = " ".join(context.args)
    if not msg:
        await update.message.reply_text("အသုံးပြုပုံ: /setmsg Your message")
        return
    messages.append(msg)
    await update.message.reply_text("✅ Message ထည့်ပြီးပါပြီ")

async def setinterval(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global interval
    if not is_admin(update):
        return
    try:
        value = int(context.args[0])
        if not 60 <= value <= 3600:
            raise ValueError
        interval = value
        await update.message.reply_text(f"✅ Interval: {interval} seconds")
    except (ValueError, IndexError):
        await update.message.reply_text("အသုံးပြုပုံ: /interval 60 (60-3600 seconds)")

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return
    await update.message.reply_text(
        f"Auto: {'ON' if auto_enabled else 'OFF'}\n"
        f"Interval: {interval}s\n"
        f"Messages: {len(messages)}"
    )

async def panel_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global auto_enabled
    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_ID:
        await query.answer("Admin Only!", show_alert=True)
        return

    if query.data == "troll":
        await query.message.reply_text(random.choice(messages))
    elif query.data == "on":
        auto_enabled = True
        await query.message.reply_text("▶️ Auto enabled")
    elif query.data == "off":
        auto_enabled = False
        await query.message.reply_text("⏹ Auto disabled")
    elif query.data == "status":
        await query.message.reply_text(
            f"Auto: {auto_enabled}\nInterval: {interval}s"
        )

async def auto_loop(app):
    global auto_enabled
    while True:
        await asyncio.sleep(interval)
        if not auto_enabled:
            continue

        # Auto messages are only sent to opted-in chats.
        for chat_id in list(last_sent):
            try:
                await app.bot.send_message(
                    chat_id=chat_id,
                    text=random.choice(messages)
                )
            except Exception:
                pass

async def join_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return
    chat = update.effective_chat
    last_sent[chat.id] = True
    await update.message.reply_text("✅ This group opted in to Troll messages.")

async def leave_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return
    chat = update.effective_chat
    last_sent.pop(chat.id, None)
    await update.message.reply_text("Auto messages disabled for this group.")

async def post_init(app):
    app.create_task(auto_loop(app))

def main():
    if not TOKEN or not ADMIN_ID:
        raise RuntimeError("Set BOT_TOKEN and ADMIN_ID environment variables")

    app = (
        Application.builder()
        .token(TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("troll", troll))
    app.add_handler(CommandHandler("setmsg", setmsg))
    app.add_handler(CommandHandler("interval", setinterval))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("join", join_chat))
    app.add_handler(CommandHandler("leave", leave_chat))
    app.add_handler(CallbackQueryHandler(panel_button))

    print("Troll Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
