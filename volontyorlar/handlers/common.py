from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from keyboards import get_admin_menu, get_back_button
from database import Database
from utils import safe_edit_or_answer

router = Router()
db = Database()

# Admin ID ni config dan import qilish
from config import ADMIN_ID


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Start komandasi - volontyorlar uchun"""
    volunteer = db.get_volunteer_by_tg_id(message.from_user.id)

    if volunteer:
        await message.answer(
            f"Assalomu alaykum, {volunteer['ism']}! 👋\n\n"
            f"Siz volontyorlar tizimida ro'yxatdansiz.\n"
            f"Tadbirlar haqida xabarlar olasiz."
        )
    else:
        await message.answer(
            "Assalomu alaykum! 👋\n\n"
            "Siz hali tizimda ro'yxatdan o'tmagansiz.\n"
            "Admin sizni tizimga qo'shgach, xabarlar olasiz."
        )


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Admin panel"""
    if message.from_user.id != ADMIN_ID:
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return

    await message.answer(
        "🔧 <b>Admin Panel</b>\n\n"
        "Kerakli amalni tanlang:",
        reply_markup=get_admin_menu()
    )


@router.callback_query(F.data == "back_to_admin")
async def back_to_admin(callback: CallbackQuery, state: FSMContext):
    """Admin paneliga qaytish"""
    await state.clear()

    await safe_edit_or_answer(
        callback.message,
        "🔧 <b>Admin Panel</b>\n\n"
        "Kerakli amalni tanlang:",
        reply_markup=get_admin_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def cancel_action(callback: CallbackQuery, state: FSMContext):
    """Amalni bekor qilish"""
    await state.clear()

    await safe_edit_or_answer(
        callback.message,
        "❌ Amal bekor qilindi.\n\n"
        "🔧 <b>Admin Panel</b>\n\n"
        "Kerakli amalni tanlang:",
        reply_markup=get_admin_menu()
    )
    await callback.answer()