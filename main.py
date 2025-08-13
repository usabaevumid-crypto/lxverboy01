# -*- coding: utf-8 -*-
"""
lxverboy — умный Telegram-ассистент на Render (webhook).
Технологии:
- pyTelegramBotAPI (TeleBot)
- Flask + gunicorn (production-ready веб-сервер на Render)
- OpenAI Chat Completions (GPT-4o-mini по умолчанию)
Переменные окружения, которые нужно задать в Render → Environment:
- BOT_TOKEN           — токен от @BotFather
- OPENAI_API_KEY      — ключ OpenAI
- OWNER_ID (необязательно) — если указать, бот будет отвечать только этому user_id
- APP_URL             — публичный URL сервиса на Render, например https://lxverboy.onrender.com
- BOT_NAME            — имя бота, по умолчанию 'lxverboy'
"""

import os
from flask import Flask, request
import telebot
from telebot.types import Update

# --- Настройки из окружения ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OWNER_ID = os.getenv("OWNER_ID", "").strip()  # можно оставить пустым
APP_URL = os.getenv("APP_URL", "").rstrip("/")  # пример: https://lxverboy.onrender.com
BOT_NAME = os.getenv("BOT_NAME", "lxverboy")

if not BOT_TOKEN:
    raise RuntimeError("Переменная окружения BOT_TOKEN не задана")
if not APP_URL:
    raise RuntimeError("Переменная окружения APP_URL не задана (публичный URL сервиса на Render)")

# --- Инициализация ---
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# --- OpenAI (SDK v1) ---
from openai import OpenAI
openai_client = OpenAI(api_key=OPENAI_API_KEY)

SYSTEM_PROMPT = (
    "Ты — дружелюбный и лаконичный ассистент по имени " + BOT_NAME + ". "
    "Отвечай на языке пользователя (русский или английский), будь точным и полезным. "
    "Избегай лишней 'литературности'. Если вопрос неясен — уточняй. "
)

def ai_reply(user_text: str) -> str:
    if not OPENAI_API_KEY:
        return "OpenAI API ключ не настроен. Добавь OPENAI_API_KEY в Environment на Render."
    try:
        completion = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text}
            ],
            temperature=0.6,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Ошибка ИИ: {e}"

def is_allowed(user_id: int) -> bool:
    if OWNER_ID:
        return str(user_id) == str(OWNER_ID)
    return True

# --- Handlers ---
@bot.message_handler(commands=["start"])
def handle_start(message):
    if not is_allowed(message.from_user.id):
        bot.reply_to(message, "⛔ Этот бот личный. Доступ запрещён.")
        return
    bot.reply_to(
        message,
        f"Привет! Я {BOT_NAME} — твой личный ИИ-ассистент.\n"
        "Напиши вопрос или используй команды:\n"
        "/help — помощь\n/about — о боте"
    )

@bot.message_handler(commands=["help"])
def handle_help(message):
    if not is_allowed(message.from_user.id):
        bot.reply_to(message, "⛔ Этот бот личный. Доступ запрещён.")
        return
    bot.reply_to(
        message,
        "Я умею отвечать на вопросы, писать тексты, объяснять, переводить и многое другое.\n"
        "Просто напиши сообщение — я отвечу как ChatGPT."
    )

@bot.message_handler(commands=["about"])
def handle_about(message):
    if not is_allowed(message.from_user.id):
        bot.reply_to(message, "⛔ Этот бот личный. Доступ запрещён.")
        return
    bot.reply_to(
        message,
        f"{BOT_NAME} — Telegram-ассистент на OpenAI. Работает на Render через webhook."
    )

@bot.message_handler(func=lambda m: True, content_types=['text'])
def handle_text(message):
    if not is_allowed(message.from_user.id):
        bot.reply_to(message, "⛔ Этот бот личный. Доступ запрещён.")
        return
    user_text = message.text.strip()
    reply = ai_reply(user_text)
    bot.reply_to(message, reply)

# --- Flask routes для Webhook ---
@app.route("/")
def index():
    # При открытии корня — заодно выставляем вебхук.
    bot.remove_webhook()
    bot.set_webhook(url=f"{APP_URL}/{BOT_TOKEN}")
    return f"Webhook set for {BOT_NAME}", 200

@app.route(f"/{BOT_TOKEN}", methods=["POST"])
def telegram_webhook():
    # Telegram будет POST'ить апдейты сюда
    if request.headers.get('content-type') == 'application/json':
        json_str = request.get_data().decode('utf-8')
        update = Update.de_json(json_str)
        bot.process_new_updates([update])
        return "ok", 200
    return "unsupported", 400

# Точка входа для gunicorn: `web: gunicorn main:app`
# Локальный запуск: `python main.py`
if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
