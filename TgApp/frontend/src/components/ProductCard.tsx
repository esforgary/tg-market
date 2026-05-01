import React from "react";
import Button from "react-bootstrap/Button";
import "./ProductCard.scss";

export interface Product {
  id: number;
  name: string;
  description: string;
  price: number;
  image_url: string;
  stock: number;
}

interface ProductCardProps {
  product: Product;
  onBuy: (product: Product) => void;
}

const ProductCard: React.FC<ProductCardProps> = ({ product, onBuy }) => {
  return (
    <div className="product-card">
      <img
        src={product.image_url}
        alt={product.name}
        className="product-card__image"
      />

      <h3 className="product-card__title">{product.name}</h3>
      <p className="product-card__description">{product.description}</p>

      <Button
        className="product-card__button"
        onClick={() => onBuy(product)}
      >
        {product.price}₽
      </Button>
    </div>
  );
};

export default ProductCard;
