import asyncio

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
from loguru import logger

from config import settings
from redis_pool import close_redis, init_redis
from support_router import support_router
from user_router import user_router

logger.info("Бот запущен!")
# Создаем объекты бота и диспетчера
bot = Bot(token=settings.TG_API_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def handle_start(message: Message):
    await message.answer("Здравствуйте, опишите вашу проблему")


async def main():
    # 1) Redis до поллинга
    await init_redis(settings.REDIS_URL)

    # 2) Роутеры
    dp.include_router(user_router)
    dp.include_router(support_router)

    try:
        await dp.start_polling(bot)
    finally:
        # 3) Корректно закрываем Redis
        await close_redis()


if __name__ == "__main__":
    asyncio.run(main())
