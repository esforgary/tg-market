import asyncio
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand, BotCommandScopeDefault, BotCommandScopeChat
from aiogram.fsm.storage.memory import MemoryStorage

from app.config import BOT_TOKEN, ADMINS
from app.handlers import admin, user

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# Подключаем роутеры
dp.include_router(user.router)
dp.include_router(admin.router)


async def set_commands():
    # Команды для всех пользователей
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Запустить бота"),
            BotCommand(command="shop", description="Открыть магазин"),
        ],
        scope=BotCommandScopeDefault(),
    )

    # Команды только для админов
    for admin_id in ADMINS:
        await bot.set_my_commands(
            [
                BotCommand(command="start", description="Запустить бота"),
                BotCommand(command="shop", description="Открыть магазин"),
                BotCommand(command="add", description="Добавить товар"),
                BotCommand(command="delete", description="Удалить товар"),
                BotCommand(command="drop", description="Удалить всё"),
            ],
            scope=BotCommandScopeChat(chat_id=admin_id),
        )


async def main():
    await set_commands()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
    print("Бот запущен...")

    
