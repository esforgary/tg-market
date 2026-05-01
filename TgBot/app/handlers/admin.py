from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from app.database import SessionLocal
from app.models.product import Product
from app.config import ADMINS
from aiogram.filters import Command

router = Router()

# ----------------------
# Проверка администратора
# ----------------------
def is_admin(user_id: int) -> bool:
    return user_id in ADMINS

# ----------------------
# FSM для добавления одного товара
# ----------------------
class AddProduct(StatesGroup):
    name = State()
    description = State()
    price = State()
    image_url = State()
    color = State()
    stock = State()

# ----------------------
# Кнопка "Отменить" для FSM
# ----------------------
def cancel_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_fsm")]
        ]
    )

# ----------------------
# Главное меню добавления
# ----------------------
@router.message(Command("add"))
async def add_menu(message: Message):
    if not is_admin(message.from_user.id):
        return

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="➕ Добавить один товар", callback_data="add_single"),
                InlineKeyboardButton(text="📂 Добавить несколько через файл", callback_data="add_bulk")
            ],
            [
                InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_action")
            ]
        ]
    )
    await message.answer("Выберите способ добавления товара:", reply_markup=keyboard)

# ----------------------
# Главное меню удаления
# ----------------------
@router.message(Command("delete"))
async def delete_menu(message: Message):
    if not is_admin(message.from_user.id):
        return

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📝 Выбрать товар", callback_data="delete_select"),
                InlineKeyboardButton(text="🗑 Очистить базу", callback_data="delete_all_confirm")
            ],
            [
                InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_action")
            ]
        ]
    )
    await message.answer("Выберите действие:", reply_markup=keyboard)

# ----------------------
# Callback главного меню добавления
# ----------------------
@router.callback_query(F.data == "add_single")
async def add_single_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(AddProduct.name)
    await callback.message.edit_text(
        "Введите название товара:",
        reply_markup=cancel_keyboard()
    )

@router.callback_query(F.data == "add_bulk")
async def add_bulk_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "📂 Пришлите файл в формате Excel, CSV или JSON с товарами. "
        "Каждая строка должна содержать: имя, описание, цену, ссылку на изображение, количество.",
        reply_markup=cancel_keyboard()
    )

# ----------------------
# Callback главного меню удаления
# ----------------------
@router.callback_query(F.data == "delete_select")
async def delete_select_callback(callback: CallbackQuery):
    db = SessionLocal()
    products = db.query(Product).all()
    db.close()

    if not products:
        await callback.message.edit_text("Список товаров пуст.")
        return

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"{p.name} - ${p.price}", callback_data=f"confirm_delete_{p.id}")]
            for p in products
        ] + [
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_action")]
        ]
    )
    await callback.message.edit_text("Выберите товар для удаления:", reply_markup=kb)


# -----------------------------
# Подтверждение удаления
# -----------------------------
@router.callback_query(F.data.startswith("confirm_delete_"))
async def confirm_delete_product(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[-1])
    db = SessionLocal()
    product = db.query(Product).filter(Product.id == product_id).first()
    if product:
        db.delete(product)
        db.commit()
        text = f"🗑 Товар '{product.name}' удалён."
    else:
        text = "❌ Товар не найден."
    db.close()
    await callback.message.edit_text(text)


@router.callback_query(F.data == "cancel_action")
async def cancel_action(callback: CallbackQuery):
    await callback.message.edit_text("Действие отменено.")

# ----------------------
# Очистка базы — сначала подтверждение
# ----------------------
@router.callback_query(F.data == "delete_all_confirm")
async def delete_all_confirm(callback: CallbackQuery):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Да, удалить всё", callback_data="delete_all"),
                InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_action")
            ]
        ]
    )
    await callback.message.edit_text("⚠ Вы уверены, что хотите удалить все товары?", reply_markup=kb)

@router.callback_query(F.data == "delete_all")
async def delete_all(callback: CallbackQuery):
    db = SessionLocal()
    count = db.query(Product).delete()
    db.commit()
    db.close()
    await callback.message.edit_text(f"🗑 Удалено {count} товаров из базы.")

# ----------------------
# Callback для отмены любого действия
# ----------------------
@router.callback_query(F.data == "cancel_action")
async def cancel_action(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Действие отменено.")

# ----------------------
# Callback для отмены FSM
# ----------------------
@router.callback_query(F.data == "cancel_fsm")
async def cancel_fsm_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("✅ Добавление товара отменено.")

# ----------------------
# FSM шаги добавления одного товара
# ----------------------
@router.message(AddProduct.name)
async def product_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AddProduct.description)
    await message.answer("Введите описание товара:", reply_markup=cancel_keyboard())

@router.message(AddProduct.description)
async def product_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await state.set_state(AddProduct.price)
    await message.answer("Введите цену товара (например: 199.99):", reply_markup=cancel_keyboard())

@router.message(AddProduct.price)
async def product_price(message: Message, state: FSMContext):
    try:
        price = float(message.text)
    except ValueError:
        await message.answer("❌ Некорректная цена. Попробуйте снова:", reply_markup=cancel_keyboard())
        return
    await state.update_data(price=price)
    await state.set_state(AddProduct.image_url)
    await message.answer("Отправьте ссылку на изображение товара:", reply_markup=cancel_keyboard())

@router.message(AddProduct.image_url)
async def product_image(message: Message, state: FSMContext):
    await state.update_data(image_url=message.text)
    await state.set_state(AddProduct.color)
    await message.answer(
        "Введите цвет товара в формате HEX (например: #FF0000):",
        reply_markup=cancel_keyboard()  # кнопка отмены
    )

@router.message(AddProduct.color)
async def product_color(message: Message, state: FSMContext):
    color = message.text.strip()

    # проверка формата цвета
    if not color.startswith("#") or len(color) != 7:
        # клавиатура с кнопками "Пропустить" и "Отмена" в одном ряду
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="Пропустить", callback_data="skip_color"),
                    InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_action")
                ]
            ]
        )
        await message.answer(
            "❌ Некорректный формат. Введите HEX-код, например #FF0000:",
            reply_markup=keyboard
        )
        return

    # если формат верный — сохраняем и идём к складу
    await state.update_data(color=color)
    await state.set_state(AddProduct.stock)
    
    # клавиатура с кнопкой "Отмена" для следующего шага
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_action")]
        ]
    )
    await message.answer(
        "Введите количество на складе:",
        reply_markup=keyboard
    )

@router.callback_query(F.data == "skip_color")
async def skip_color_callback(callback: CallbackQuery, state: FSMContext):
    await state.update_data(color=None)
    await state.set_state(AddProduct.stock)
    await callback.message.edit_text(
        "Вы пропустили выбор цвета.\nВведите количество на складе:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_action")]
            ]
        )
    )


@router.message(AddProduct.image_url)
async def product_image(message: Message, state: FSMContext):
    await state.update_data(image_url=message.text)
    await state.set_state(AddProduct.stock)
    await message.answer("Введите количество на складе:", reply_markup=cancel_keyboard())

@router.message(AddProduct.stock)
async def product_stock(message: Message, state: FSMContext):
    try:
        stock = int(message.text)
    except ValueError:
        await message.answer("❌ Некорректное число. Попробуйте снова:", reply_markup=cancel_keyboard())
        return

    data = await state.get_data()
    db = SessionLocal()
    product = Product(
        name=data['name'],
        description=data['description'],
        price=data['price'],
        image_url=data['image_url'],
        color=data.get('color', None),
        stock=stock
    )
    db.add(product)
    db.commit()
    db.close()

    await state.clear()
    await message.answer("✅ Товар успешно добавлен!")
