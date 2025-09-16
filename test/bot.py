import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

# Конфигурация
BOT_TOKEN = os.environ.get('BOT_TOKEN', '8206130580:AAG91R9Bnp2pYG0z9v1eRJmH8oZvThsN9eA')
ADMIN_ID = 8036875641
SERVER_URL = os.environ.get('SERVER_URL', 'https://ваш-сервер.railway.app')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📋 Открыть задания", web_app={"url": f"{SERVER_URL}"})]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.effective_user.id == ADMIN_ID:
        await update.message.reply_text(
            "👋 Привет, администратор! Используйте команды для управления заданиями.",
            reply_markup=reply_markup
        )
    else:
        await update.message.reply_text(
            "👋 Добро пожаловать! Нажмите кнопку ниже чтобы открыть задания.",
            reply_markup=reply_markup
        )

def main():
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.run_polling()

if __name__ == '__main__':
    main()