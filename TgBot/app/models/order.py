from sqlalchemy import Column, Integer, String, Float, ForeignKey
from app.database import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    username = Column(String)
    product_id = Column(Integer, ForeignKey("products.id"))
    price = Column(Float)
    color = Column(String, nullable=True)  # HEX-код цвета
    status = Column(String, default="new")
