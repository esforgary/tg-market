from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import SessionLocal
from app.models.product import Product
from aiogram import Bot
from app.config import BOT_TOKEN, ORDER_CHANNEL_ID

app = FastAPI()

# Разрешаем React фронтенду
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # прод: конкретный домен
    allow_methods=["*"],
    allow_headers=["*"],
)

bot = Bot(token=BOT_TOKEN)

# ----------------------
# Получаем товары
# ----------------------
@app.get("/products")
def get_products():
    db = SessionLocal()
    products = db.query(Product).filter(Product.stock >= 1).all()
    db.close()
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "price": p.price,
            "image_url": p.image_url,
            "color": p.color,
            "stock": p.stock
        }
        for p in products
    ]

# ----------------------
# Оформление заказа
# ----------------------
@app.post("/order")
async def create_order(order: dict):
    """
    order = {
        "product_id": 1,
        "product_name": "iPhone 14",
        "price": 999.99,
        "user_name": "Иван Иванов",
        "user_id": 123456
    }
    """
    text = (
        f"🛒 Новый заказ!\n"
        f"Товар: {order['product_name']}\n"
        f"Цена: {order['price']}$\n"
        f"Пользователь: {order['user_name']} ({order['user_id']})"
    )
    if "image_url" in order:
        await bot.send_photo(chat_id=ORDER_CHANNEL_ID, photo=order['image_url'], caption=text)
    else:
        await bot.send_message(chat_id=ORDER_CHANNEL_ID, text=text)

    return {"status": "ok"}
