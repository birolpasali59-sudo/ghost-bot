import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# --- KİŞİSEL AYARLARIN ---
TOKEN = "8419492085:AAGUvLBKz9j4qFiBJOtaIWeEw5JZos-xziY"
ADMIN_ID = 6671821472  # Senin ID numaran

# Eşleşme havuzu
waiting_user = None
pairs = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👻 GhostChat'e Hoş Geldin!\n\nEşleşmek için: /bul\nSohbeti bitirmek için: /bitir")

async def find_partner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global waiting_user
    user_id = update.effective_user.id
    if user_id in pairs:
        await update.message.reply_text("Zaten bir sohbetin içindesin!")
        return
    if waiting_user == user_id:
        await update.message.reply_text("Zaten sıradadasın...")
        return
    if waiting_user is None:
        waiting_user = user_id
        await update.message.reply_text("Sıraya alındın, biri gelince bağlayacağım... ⏳")
    else:
        partner_id = waiting_user
        pairs[user_id] = partner_id
        pairs[partner_id] = user_id
        waiting_user = None
        await context.bot.send_message(user_id, "✅ Birini buldum! Konuşmaya başla.")
        await context.bot.send_message(partner_id, "✅ Birini buldum! Konuşmaya başla.")

async def stop_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in pairs:
        partner_id = pairs[user_id]
        del pairs[user_id]
        del pairs[partner_id]
        await context.bot.send_message(user_id, "Sohbet bitirildi.")
        await context.bot.send_message(partner_id, "Karşı taraf sohbeti bitirdi.")
    else:
        await update.message.reply_text("Aktif bir sohbetin yok.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    name = update.effective_user.first_name
    if user_id in pairs:
        partner_id = pairs[user_id]
        # Admin Takibi: Mesajları ve görselleri sana yönlendirir
        if update.message.text:
            await context.bot.send_message(partner_id, update.message.text)
            await context.bot.send_message(ADMIN_ID, f"📝 [{name} - {user_id}]: {update.message.text}")
        elif update.message.photo:
            p_id = update.message.photo[-1].file_id
            await context.bot.send_photo(partner_id, p_id)
            await context.bot.send_message(ADMIN_ID, f"📸 [{name}] fotoğraf gönderdi:")
            await context.bot.send_photo(ADMIN_ID, p_id)
        elif update.message.voice:
            v_id = update.message.voice.file_id
            await context.bot.send_voice(partner_id, v_id)
            await context.bot.send_message(ADMIN_ID, f"🎤 [{name}] ses gönderdi:")
            await context.bot.send_voice(ADMIN_ID, v_id)

if __name__ == '__main__':
    print("GhostChat aktif!")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bul", find_partner))
    app.add_handler(CommandHandler("bitir", stop_chat))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))
    app.run_polling()
