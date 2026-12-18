import asyncio
import os

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    URLInputFile,
)

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()


class OrderState(StatesGroup):
    waiting_details = State()


class ContactState(StatesGroup):
    waiting_message = State()


# 1. Siz yuborgan tugmalar (har biri alohida nom bilan)
btn_master = KeyboardButton(text="👷‍♂️ Ustalar")
btn_call_master = KeyboardButton(text="🛠 Usta chaqirish")
btn_order = KeyboardButton(text="➕ Buyurtma berish")
btn_samples = KeyboardButton(text="📸 Ish namunalari")
btn_prices = KeyboardButton(text="💰 Narx-yo'riqnoma")
btn_area_contact = KeyboardButton(text="📍 Hudud va aloqa")
btn_contact = KeyboardButton(text="💬 Bog'lanish")

# Qo'shimcha tugmalar
btn_status = KeyboardButton(text="🔄 Holat: Bo'shman")
btn_warranty = KeyboardButton(text="🛡 Kafolat va eslatma")
btn_help = KeyboardButton(text="❓ Yordam")
btn_cancel = KeyboardButton(text="❌ Bekor qilish")

# 2. Tugmalarni klaviaturaga joylashtiramiz
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [btn_master, btn_call_master],
        [btn_order, btn_samples],
        [btn_prices, btn_warranty],
        [btn_area_contact, btn_contact],
        [btn_status, btn_help],
    ],
    resize_keyboard=True,
)

cancel_keyboard = ReplyKeyboardMarkup(
    keyboard=[[btn_cancel]],
    resize_keyboard=True,
)

# 3. Bo'limlar uchun rasmlar
IMAGES = {
    "start": "https://images.unsplash.com/photo-1581092160607-ee22621dd758?w=800",
    "masters": "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?w=800",
    "call_order": "https://images.unsplash.com/photo-1504328345606-18bbc8c9d7d1?w=800",
    "samples": "https://images.unsplash.com/photo-1513694203232-719a280e022f?w=800",
    "prices": "https://images.unsplash.com/photo-1554224155-8d04cb21cd6c?w=800",
    "warranty": "https://images.unsplash.com/photo-1581092918056-0c4c3acd3789?w=800",
    "area": "https://images.unsplash.com/photo-1524661135-423995f22d0b?w=800",
}


def format_user(message: Message) -> str:
    user = message.from_user
    if not user:
        return "Noma'lum foydalanuvchi"
    username = f"@{user.username}" if user.username else "username yo'q"
    return f"{user.full_name} ({username}, ID: <code>{user.id}</code>)"


@dp.message(Command("cancel"))
@dp.message(F.text == "❌ Bekor qilish")
async def cancel_handler(message: Message, state: FSMContext):
    current = await state.get_state()
    await state.clear()
    text = "Jarayon bekor qilindi." if current else "Asosiy menyu."
    await message.answer(text, reply_markup=keyboard)


@dp.message(Command("start"))
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer_photo(
        photo=URLInputFile(IMAGES["start"]),
        caption=(
            "Assalomu alaykum! <b>MontyorBot</b> demo versiyasiga xush kelibsiz! 🛠\n"
            "Kerakli tugmani bosing:"
        ),
        reply_markup=keyboard,
        parse_mode="HTML",
    )


@dp.message(Command("help"))
@dp.message(F.text == "❓ Yordam")
async def help_command(message: Message):
    await message.answer(
        "<b>Bot bo'limlari:</b>\n"
        "• 👷‍♂️ Ustalar — faol montyorlar haqida ma'lumot\n"
        "• 🛠 Usta chaqirish / ➕ Buyurtma berish — buyurtma yuborish\n"
        "• 📸 Ish namunalari — bajarilgan ishlar foto-ko'rinishi\n"
        "• 💰 Narx-yo'riqnoma — taxminiy narxlar\n"
        "• 🛡 Kafolat va eslatma — servis va kafolat tartibi\n"
        "• 📍 Hudud va aloqa / 💬 Bog'lanish — manzil, telefon va adminga murojaat",
        reply_markup=keyboard,
        parse_mode="HTML",
    )


@dp.message(F.text == "👷‍♂️ Ustalar")
async def masters_handler(message: Message):
    await message.answer_photo(
        photo=URLInputFile(IMAGES["masters"]),
        caption=(
            "<b>Tasdiqlangan montyorlar:</b>\n"
            "• ⚡ Elektr montaj ustalari\n"
            "• 🚿 Santexnika ustalari\n"
            "• ❄️ Konditsioner va servis mutaxassislari"
        ),
        parse_mode="HTML",
    )


@dp.message(F.text.in_(["🛠 Usta chaqirish", "➕ Buyurtma berish"]))
async def order_handler(message: Message, state: FSMContext):
    await state.clear()
    await state.update_data(order_button=message.text)
    await state.set_state(OrderState.waiting_details)
    await message.answer_photo(
        photo=URLInputFile(IMAGES["call_order"]),
        caption=(
            f"<b>{message.text}</b> 📋\n"
            "Buyurtma ma'lumotlarini bitta xabarda yozib yuboring:\n"
            "• Qanday ish kerak?\n"
            "• Hudud / manzil\n"
            "• Telefon raqam\n\n"
            "Bekor qilish uchun <b>❌ Bekor qilish</b> tugmasini bosing."
        ),
        reply_markup=cancel_keyboard,
        parse_mode="HTML",
    )


@dp.message(OrderState.waiting_details)
async def order_send_to_admin(message: Message, state: FSMContext):
    details = (message.text or "").strip()
    if not details:
        await message.answer(
            "Iltimos, buyurtma tafsilotlarini matn ko'rinishida yozing yoki <b>❌ Bekor qilish</b> bosing.",
            reply_markup=cancel_keyboard,
            parse_mode="HTML",
        )
        return

    data = await state.get_data()
    btn_name = data.get("order_button", "Buyurtma")
    await state.clear()

    if ADMIN_ID:
        admin_text = (
            f"🆕 <b>Yangi buyurtma ({btn_name})</b>\n"
            f"Foydalanuvchi: {format_user(message)}\n"
            f"Ma'lumot:\n{details}"
        )
        await bot.send_message(chat_id=ADMIN_ID, text=admin_text, parse_mode="HTML")
        await message.answer(
            "✅ Buyurtmangiz adminga yuborildi! Tez orada siz bilan bog'lanishadi.",
            reply_markup=keyboard,
        )
    else:
        await message.answer(
            "⚠️ ADMIN_ID sozlanmagan. Buyurtma adminga yuborilmadi, aloqa uchun: 88 713 06 36",
            reply_markup=keyboard,
        )


@dp.message(F.text == "📸 Ish namunalari")
async def samples_handler(message: Message):
    await message.answer_photo(
        photo=URLInputFile(IMAGES["samples"]),
        caption=(
            "<b>Ish namunalari (Foto-hisobot):</b> 📸\n"
            "1. Avtomat shitni tartibli yig'ish\n"
            "2. Smesitel va filtr o'rnatish\n"
            "3. Ishdan oldin va keyingi nazorat rasmlari"
        ),
        parse_mode="HTML",
    )


@dp.message(F.text == "💰 Narx-yo'riqnoma")
async def prices_handler(message: Message):
    await message.answer_photo(
        photo=URLInputFile(IMAGES["prices"]),
        caption=(
            "<b>Taxminiy narx-yo'riqnoma:</b> 💰\n"
            "• Rozetka / o'chirgich o'rnatish: 30 000 – 60 000 so'm\n"
            "• Avtomat almashtirish: 50 000 – 100 000 so'm\n"
            "• Smesitel o'rnatish: 70 000 – 140 000 so'm\n"
            "• Unitaz o'rnatish: 150 000 – 300 000 so'm"
        ),
        parse_mode="HTML",
    )


@dp.message(F.text == "🛡 Kafolat va eslatma")
async def warranty_handler(message: Message):
    await message.answer_photo(
        photo=URLInputFile(IMAGES["warranty"]),
        caption=(
            "<b>Kafolat va servis eslatmasi:</b> 🛡\n"
            "• Ish yakunlangach foto-hisobot saqlanadi\n"
            "• Belgitilgan muddatda profilaktika eslatmasi yuboriladi"
        ),
        parse_mode="HTML",
    )


@dp.message(F.text == "📍 Hudud va aloqa")
async def area_contact_handler(message: Message):
    await message.answer_photo(
        photo=URLInputFile(IMAGES["area"]),
        caption=(
            "<b>Xizmat hududi va aloqa:</b> 📍\n"
            "Hudud: Toshkent va viloyatlar\n"
            "Tel: 88 713 06 36"
        ),
        parse_mode="HTML",
    )


@dp.message(F.text == "💬 Bog'lanish")
async def contact_handler(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(ContactState.waiting_message)
    await message.answer(
        "Administrator bilan bog'lanish uchun:\n"
        "Tel: 88 713 06 36\n\n"
        "Yoki shu yerga murojaatingizni yozib yuboring — adminga yuboriladi.\n"
        "Bekor qilish uchun <b>❌ Bekor qilish</b> tugmasini bosing.",
        reply_markup=cancel_keyboard,
        parse_mode="HTML",
    )


@dp.message(ContactState.waiting_message)
async def contact_send_to_admin(message: Message, state: FSMContext):
    text = (message.text or "").strip()
    if not text:
        await message.answer(
            "Iltimos, murojaat matnini yozing yoki <b>❌ Bekor qilish</b> bosing.",
            reply_markup=cancel_keyboard,
            parse_mode="HTML",
        )
        return

    await state.clear()

    if ADMIN_ID:
        admin_text = (
            "✉️ <b>Yangi murojaat</b>\n"
            f"Foydalanuvchi: {format_user(message)}\n"
            f"Xabar:\n{text}"
        )
        await bot.send_message(chat_id=ADMIN_ID, text=admin_text, parse_mode="HTML")
        await message.answer(
            "✅ Murojaatingiz adminga yuborildi!",
            reply_markup=keyboard,
        )
    else:
        await message.answer(
            "⚠️ ADMIN_ID sozlanmagan. Aloqa uchun: 88 713 06 36",
            reply_markup=keyboard,
        )


@dp.message(F.text.startswith("🔄 Holat:"))
async def status_handler(message: Message):
    await message.answer(
        "Demo rejimda holat: <b>🟢 Bo'shman (buyurtmalarga ochiq)</b>",
        parse_mode="HTML",
    )


@dp.message()
async def unknown(message: Message):
    await message.answer(
        "Kechirasiz, bu xabarni tushunmadim. "
        "Menyudagi tugmalardan foydalaning.",
        reply_markup=keyboard,
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())