import os
from fastapi import FastAPI, Request, HTTPException
from aiogram import Bot, Dispatcher, types
from aiogram.types import Message
from aiogram.dispatcher.webhook import get_new_configured_app
from aiogram.utils.executor import start_webhook

API_TOKEN = os.getenv("API_TOKEN")  # Твой токен бота из переменных окружения
WEBHOOK_HOST = os.getenv("WEBHOOK_HOST")  # Например https://sdtyu.onrender.com
WEBHOOK_PATH = f"/webhook/{API_TOKEN}"
WEBHOOK_URL = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"

GROUP_CHAT_ID = os.getenv("GROUP_CHAT_ID")  # Например "@hhhltewcbut"

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

app = FastAPI()

# Хендлер старт
@dp.message_handler(commands=['start'])
async def start_handler(message: types.Message):
    await message.answer(
        "Привет! Если вы ищете работу без вложений — напишите «🚀 Хочу попробовать»."
    )

# Хендлер для текста "🚀 Хочу попробовать"
@dp.message_handler(lambda message: message.text == "🚀 Хочу попробовать")
async def description_handler(message: types.Message):
    text = (
        "💼 Описание работы:\n\n"
        "1️⃣ Вы находите заказчика, который нуждается в отзывах.\n"
        "2️⃣ Вы публикуете заказы в нашем канале, который мы вам предоставляем.\n"
        "3️⃣ Клиенты пишут вам, и вы объясняете им, как правильно написать отзыв.\n"
        "4️⃣ Вы самостоятельно назначаете цену за отзыв.\n\n"
        "💰 Например:\n"
        "• Заказчик платит 100 ₽ за отзыв.\n"
        "• Вы платите исполнителю 50 ₽.\n"
        "• Остальное — ваша прибыль.\n"
        "• При этом 15% с каждого выполненного отзыва вы отдаёте нам как комиссию.\n\n"
        "🔔 Комиссия начисляется только с реально выполненных и подтверждённых отзывов.\n\n"
        "📌 Если вы не можете найти заказчиков, мы пришлём бесплатный пример, где можно брать отзывы бесплатно."
    )
    await message.answer(text)

# Пересылка всех сообщений в группу (заявки)
@dp.message_handler()
async def forward_to_group(message: types.Message):
    try:
        await bot.send_message(GROUP_CHAT_ID, f"Новая заявка:\n\nОт @{message.from_user.username or message.from_user.id}:\n{message.text}")
    except Exception as e:
        print(f"Ошибка при пересылке заявки: {e}")

# Webhook обработчик
@app.post(WEBHOOK_PATH)
async def webhook_handler(request: Request):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    update = types.Update(**data)
    await dp.process_update(update)
    return {"ok": True}

# При старте устанавливаем webhook
@app.on_event("startup")
async def on_startup():
    await bot.set_webhook(WEBHOOK_URL)
    print(f"Webhook установлен: {WEBHOOK_URL}")

# При остановке удаляем webhook
@app.on_event("shutdown")
async def on_shutdown():
    await bot.delete_webhook()
    print("Webhook удалён")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("ppp:app", host="0.0.0.0", port=port, reload=False)
