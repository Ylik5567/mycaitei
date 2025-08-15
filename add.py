import logging
from aiogram import Bot, Dispatcher
from aiogram.types import ChatMemberStatus
from aiohttp import web

API_TOKEN = "8292423835:AAHV2wYVpgCJhczB6qAs7_ArvweYyttLG-8"
ADMIN_IDS = [7491540319, 7839874813]  # Telegram ID админов
CHECK_CHANNELS = [
    "@DriveMcom",
    "@kotek_mods"
]

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)
logging.basicConfig(level=logging.INFO)

# Функция проверки подписки
async def check_subscription(user_id: int, channels: list):
    unsubscribed = []
    for ch in channels:
        try:
            member = await bot.get_chat_member(ch, user_id)
            if member.status in [ChatMemberStatus.LEFT, ChatMemberStatus.KICKED]:
                unsubscribed.append(ch)
        except Exception as e:
            logging.error(f"Ошибка проверки канала {ch}: {e}")
            unsubscribed.append(ch)
    return unsubscribed

# HTTP API эндпоинт для сайта
async def handle_check(request):
    data = await request.json()
    user_id = int(data.get("user_id"))
    action = data.get("action")

    if action == "check_subscription":
        unsubscribed = await check_subscription(user_id, CHECK_CHANNELS)
        return web.json_response({
            "status": "ok",
            "subscribed": len(unsubscribed) == 0,
            "missing_channels": unsubscribed
        })

    elif action == "check_admin":
        return web.json_response({
            "status": "ok",
            "is_admin": user_id in ADMIN_IDS
        })

    return web.json_response({"status": "error", "message": "Unknown action"})

# Запуск aiohttp сервера
app = web.Application()
app.router.add_post("/api", handle_check)

if __name__ == "__main__":
    web.run_app(app, host="0.0.0.0", port=8000)