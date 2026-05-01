from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import SessionLocal
from app.models.product import Product  # SQLAlchemy модель
from app.models.order import Order
from app.database import Base, engine

# Создаём все таблицы, которых нет
Base.metadata.create_all(bind=engine)


app = FastAPI()

# Разрешаем запросы с фронтенда
origins = ["http://localhost:5173"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
            "stock": p.stock,
        }
        for p in products
    ]
