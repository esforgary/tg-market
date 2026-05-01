import React, { useEffect, useState } from "react";
import ProductCard from "./components/ProductCard";
import type { Product } from "./components/ProductCard";
import './App.scss'

import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap/dist/js/bootstrap.bundle.min.js'

const App: React.FC = () => {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("http://localhost:8000/products")
      .then(res => res.json())
      .then((data: Product[]) => {
        setProducts(data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const handleBuy = (product: Product) => {
    alert(`Вы выбрали: ${product.name}`);
    // Здесь позже можно отправлять заказ в Telegram
  };

  if (loading) return <p>Загрузка...</p>;
  if (products.length === 0) return <p>Товары закончились 😢</p>;

  return (
    <div className="wrapper">
      {products.map(p => (
        <ProductCard key={p.id} product={p} onBuy={handleBuy} />
      ))}
    </div>
  );
};

export default App;
