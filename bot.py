import os, json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler

# === Konfigurasi ===
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_TOKEN_HERE")
OWNER_ID = int(os.getenv("OWNER_ID", "5300379790"))

# ID Grup
GROUPS = {
    "ForeverLegendz": -1003192260641,
    "Testing": -1003130375463
}

# Load presets
def load_presets():
    if not os.path.exists("presets.json"):
        with open("presets.json", "w") as f:
            json.dump({"default": "📢 Attention everyone!"}, f)
    with open("presets.json", "r") as f:
        return json.load(f)

presets = load_presets()

# === Fungsi Admin Check ===
def is_admin(user_id: int) -> bool:
    return user_id == OWNER_ID

# === Command /all untuk broadcast preset ===
async def all_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return await update.message.reply_text("🚫 Hanya admin yang bisa pakai perintah ini.")

    preset_key = context.args[0] if context.args else "default"
    msg = presets.get(preset_key, "📢 Attention everyone!")

    keyboard = [
        [InlineKeyboardButton("Send to ForeverLegendz", callback_data=f"send|ForeverLegendz|{preset_key}")],
        [InlineKeyboardButton("Send to Testing", callback_data=f"send|Testing|{preset_key}")]
    ]
    await update.message.reply_text(f"Preset dipilih: {preset_key}\nIsi: {msg}", reply_markup=InlineKeyboardMarkup(keyboard))

# === Handler tombol kirim preset ===
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data.split("|")
    if len(data) < 3:
        return

    action, group_key, preset_key = data
    if action == "send":
        msg = presets.get(preset_key, "📢 Attention everyone!")
        await context.bot.send_message(chat_id=GROUPS[group_key], text=msg)
        await query.edit_message_text(f"✅ Pesan preset '{preset_key}' terkirim ke {group_key}.")

# === Copy message ke grup pilihan ===
async def copy_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    text = update.message.text
    keyboard = [
        [InlineKeyboardButton("Kirim ke ForeverLegendz", callback_data=f"copy|ForeverLegendz|{text}")],
        [InlineKeyboardButton("Kirim ke Testing", callback_data=f"copy|Testing|{text}")]
    ]
    await update.message.reply_text("Pilih grup tujuan:", reply_markup=InlineKeyboardMarkup(keyboard))

# === Handler tombol copy ===
async def copy_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data.split("|")
    if len(data) < 3:
        return

    action, group_key, text = data[0], data[1], "|".join(data[2:])
    if action == "copy":
        await context.bot.send_message(chat_id=GROUPS[group_key], text=text)
        await query.edit_message_text(f"✅ Pesan berhasil dikirim ke {group_key}.")

# === Start Bot ===
def run_bot():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("all", all_command))
    app.add_handler(CallbackQueryHandler(button_handler, pattern="^send"))
    app.add_handler(CallbackQueryHandler(copy_button_handler, pattern="^copy"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, copy_handler))

    app.run_polling()
