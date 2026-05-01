export async function fetchProducts() {
  const res = await fetch("http://localhost:8000/products");
  if (!res.ok) throw new Error("Ошибка при получении товаров");
  return res.json();
}

export async function sendOrder(product, user) {
  const res = await fetch("http://localhost:8000/order", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      product_id: product.id,
      product_name: product.name,
      price: product.price,
      image_url: product.image_url,
      user_name: user.name,
      user_id: user.id,
    }),
  });
  if (!res.ok) throw new Error("Ошибка при отправке заказа");
  return res.json();
}
