from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from app.config import WEBAPP_URL

router = Router()


def catalog_keyboard():
    """Создаёт клавиатуру с кнопкой 'Каталог товаров'"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Каталог товаров",
                    web_app=WebAppInfo(url=WEBAPP_URL)
                )
            ]
        ]
    )


@router.message(F.text.in_({"/start", "/shop"}))
async def catalog_handler(message: Message):
    """
    Отправляет приветственное сообщение или открывает каталог
    в зависимости от команды /start или /shop
    """
    if not WEBAPP_URL:
        await message.answer("WebApp URL не настроен.")
        return

    text = "Привет! Здесь будет информация о нашем магазине." \
        if message.text == "/start" else "Откройте каталог товаров:"

    await message.answer(text, reply_markup=catalog_keyboard())
