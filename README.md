# lxverboy — умный Telegram‑бот на Render (webhook)

## Что внутри
- `main.py` — код бота (Flask + TeleBot webhook, OpenAI)
- `requirements.txt` — зависимости
- `Procfile` — команда запуска для Render (`gunicorn main:app`)

## Как запустить на Render
1) Создай **публичный** репозиторий на GitHub и залей туда эти файлы.
2) На https://render.com → **New → Web Service** → выбери репозиторий.
3) Настрой параметры:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn main:app`
4) Во вкладке **Environment** добавь переменные:
   - `BOT_TOKEN` — токен от @BotFather
   - `OPENAI_API_KEY` — ключ с https://platform.openai.com/api-keys
   - `APP_URL` — твой публичный URL на Render, например `https://lxverboy.onrender.com`
   - `OWNER_ID` — (опционально) твой Telegram ID, чтобы бот был приватным
   - `BOT_NAME` — `lxverboy`
5) Нажми **Create Web Service** и дождись статуса **Live**.
6) Открой публичный URL сервиса в браузере — увидишь `Webhook set ...` (это выставит webhook).
7) Напиши своему боту в Telegram.

## Локальный запуск (опционально)
Создай `.env` с переменными и запусти:
```
pip install -r requirements.txt
python main.py
```
