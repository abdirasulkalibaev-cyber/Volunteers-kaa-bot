from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import Database
from keyboards import (
    get_cancel_button,
    get_admin_menu,
    get_volunteers_list_keyboard,
    get_confirm_delete_keyboard
)
from states import AddVolunteerStates
from utils import (
    validate_phone,
    validate_day,
    validate_month,
    validate_year,
    format_volunteer_info,
    safe_edit_or_answer
)

router = Router()
db = Database()


# ===== VOLONTYOR QO'SHISH =====

@router.callback_query(F.data == "admin_add_volunteer")
async def start_add_volunteer(callback: CallbackQuery, state: FSMContext):
    """Volontyor qo'shishni boshlash"""
    await state.set_state(AddVolunteerStates.ism)

    await safe_edit_or_answer(
        callback.message,
        "➕ <b>Yangi volontyor qo'shish</b>\n\n"
        "Volontyorning <b>ismini</b> kiriting:",
        reply_markup=get_cancel_button()
    )
    await callback.answer()


@router.message(AddVolunteerStates.ism)
async def process_ism(message: Message, state: FSMContext):
    """Ismni qabul qilish"""
    await state.update_data(ism=message.text.strip())
    await state.set_state(AddVolunteerStates.familiya)

    await message.answer(
        "Volontyorning <b>familiyasini</b> kiriting:",
        reply_markup=get_cancel_button()
    )


@router.message(AddVolunteerStates.familiya)
async def process_familiya(message: Message, state: FSMContext):
    """Familiyani qabul qilish"""
    await state.update_data(familiya=message.text.strip())
    await state.set_state(AddVolunteerStates.otasining_ismi)

    await message.answer(
        "Volontyorning <b>otasining ismini</b> kiriting:",
        reply_markup=get_cancel_button()
    )


@router.message(AddVolunteerStates.otasining_ismi)
async def process_otasining_ismi(message: Message, state: FSMContext):
    """Otasining ismini qabul qilish"""
    await state.update_data(otasining_ismi=message.text.strip())
    await state.set_state(AddVolunteerStates.tugilgan_kun)

    await message.answer(
        "Tug'ilgan <b>kunini</b> kiriting (1-31):",
        reply_markup=get_cancel_button()
    )


@router.message(AddVolunteerStates.tugilgan_kun)
async def process_tugilgan_kun(message: Message, state: FSMContext):
    """Tug'ilgan kunni qabul qilish"""
    if not validate_day(message.text):
        await message.answer("❌ Noto'g'ri kun! 1 dan 31 gacha raqam kiriting:")
        return

    await state.update_data(tugilgan_kun=int(message.text))
    await state.set_state(AddVolunteerStates.tugilgan_oy)

    await message.answer(
        "Tug'ilgan <b>oyini</b> kiriting (1-12):",
        reply_markup=get_cancel_button()
    )


@router.message(AddVolunteerStates.tugilgan_oy)
async def process_tugilgan_oy(message: Message, state: FSMContext):
    """Tug'ilgan oyni qabul qilish"""
    if not validate_month(message.text):
        await message.answer("❌ Noto'g'ri oy! 1 dan 12 gacha raqam kiriting:")
        return

    await state.update_data(tugilgan_oy=int(message.text))
    await state.set_state(AddVolunteerStates.tugilgan_yil)

    await message.answer(
        "Tug'ilgan <b>yilini</b> kiriting (masalan: 2000):",
        reply_markup=get_cancel_button()
    )


@router.message(AddVolunteerStates.tugilgan_yil)
async def process_tugilgan_yil(message: Message, state: FSMContext):
    """Tug'ilgan yilni qabul qilish"""
    if not validate_year(message.text):
        await message.answer("❌ Noto'g'ri yil! 1950 dan 2020 gacha yil kiriting:")
        return

    await state.update_data(tugilgan_yil=int(message.text))
    await state.set_state(AddVolunteerStates.oqish_joyi)

    await message.answer(
        "<b>O'qish joyini</b> kiriting (masalan: TATU):",
        reply_markup=get_cancel_button()
    )


@router.message(AddVolunteerStates.oqish_joyi)
async def process_oqish_joyi(message: Message, state: FSMContext):
    """O'qish joyini qabul qilish"""
    await state.update_data(oqish_joyi=message.text.strip())
    await state.set_state(AddVolunteerStates.telefon)

    await message.answer(
        "<b>Telefon raqamini</b> kiriting (masalan: +998901234567):",
        reply_markup=get_cancel_button()
    )


@router.message(AddVolunteerStates.telefon)
async def process_telefon(message: Message, state: FSMContext):
    """Telefon raqamini qabul qilish"""
    if not validate_phone(message.text):
        await message.answer("❌ Noto'g'ri telefon raqami! Qaytadan kiriting:")
        return

    await state.update_data(telefon=message.text.strip())
    await state.set_state(AddVolunteerStates.rasm)

    await message.answer(
        "Volontyorning <b>rasmini</b> yuboring\n"
        "(yoki <code>skip</code> deb yozing):",
        reply_markup=get_cancel_button()
    )


@router.message(AddVolunteerStates.rasm, F.photo)
async def process_rasm_photo(message: Message, state: FSMContext):
    """Rasmni qabul qilish"""
    # Eng katta razmni olish
    photo = message.photo[-1]
    await state.update_data(rasm_file_id=photo.file_id)
    await state.set_state(AddVolunteerStates.tg_id)

    await message.answer(
        "Volontyorning <b>Telegram ID</b> sini kiriting\n"
        "(yoki <code>skip</code> deb yozing):",
        reply_markup=get_cancel_button()
    )


@router.message(AddVolunteerStates.rasm, F.text)
async def process_rasm_skip(message: Message, state: FSMContext):
    """Rasmni o'tkazib yuborish"""
    if message.text.lower() == 'skip':
        await state.update_data(rasm_file_id=None)
        await state.set_state(AddVolunteerStates.tg_id)

        await message.answer(
            "Volontyorning <b>Telegram ID</b> sini kiriting\n"
            "(yoki <code>skip</code> deb yozing):",
            reply_markup=get_cancel_button()
        )
    else:
        await message.answer("❌ Rasm yuboring yoki <code>skip</code> deb yozing!")


@router.message(AddVolunteerStates.tg_id)
async def process_tg_id(message: Message, state: FSMContext):
    """Telegram ID ni qabul qilish va volontyorni saqlash"""
    tg_id = None

    if message.text.lower() != 'skip':
        try:
            tg_id = int(message.text)
        except ValueError:
            await message.answer("❌ Noto'g'ri ID! Raqam kiriting yoki <code>skip</code> deb yozing:")
            return

    # Barcha ma'lumotlarni olish
    data = await state.get_data()
    data['tg_id'] = tg_id

    # Bazaga saqlash
    try:
        volunteer_id = db.add_volunteer(data)
        volunteer = db.get_volunteer_by_id(volunteer_id)

        # Tasdiqlash xabari
        text = "✅ <b>Volontyor muvaffaqiyatli qo'shildi!</b>\n\n"
        text += format_volunteer_info(volunteer)

        # Agar rasm bo'lsa, rasm bilan yuborish
        if volunteer.get('rasm_file_id'):
            await message.answer_photo(
                photo=volunteer['rasm_file_id'],
                caption=text,
                reply_markup=get_admin_menu()
            )
        else:
            await message.answer(
                text,
                reply_markup=get_admin_menu()
            )

        await state.clear()

    except Exception as e:
        await message.answer(
            f"❌ Xatolik yuz berdi: {str(e)}\n\n"
            "Qaytadan urinib ko'ring.",
            reply_markup=get_admin_menu()
        )
        await state.clear()


# ===== VOLONTYOR O'CHIRISH =====

@router.callback_query(F.data == "admin_delete_volunteer")
async def show_volunteers_to_delete(callback: CallbackQuery):
    """O'chirish uchun volontyorlar ro'yxati"""
    volunteers = db.get_all_volunteers()

    if not volunteers:
        await safe_edit_or_answer(
            callback.message,
            "❌ Hozircha volontyorlar yo'q.",
            reply_markup=get_admin_menu()
        )
        await callback.answer()
        return

    await safe_edit_or_answer(
        callback.message,
        "🗑 <b>Volontyorni o'chirish</b>\n\n"
        "O'chirmoqchi bo'lgan volontyorni tanlang:",
        reply_markup=get_volunteers_list_keyboard(volunteers, "delete_vol")
    )
    await callback.answer()


@router.callback_query(F.data.startswith("delete_vol_"))
async def confirm_delete_volunteer(callback: CallbackQuery):
    """O'chirishni tasdiqlash"""
    volunteer_id = int(callback.data.split("_")[2])
    volunteer = db.get_volunteer_by_id(volunteer_id)

    if not volunteer:
        await callback.answer("❌ Volontyor topilmadi!", show_alert=True)
        return

    text = "⚠️ <b>Volontyorni o'chirish</b>\n\n"
    text += format_volunteer_info(volunteer)
    text += "\n\n❓ Rostdan ham o'chirmoqchimisiz?"

    await safe_edit_or_answer(
        callback.message,
        text,
        reply_markup=get_confirm_delete_keyboard(volunteer_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_delete_"))
async def delete_volunteer(callback: CallbackQuery):
    """Volontyorni o'chirish"""
    volunteer_id = int(callback.data.split("_")[2])

    success = db.delete_volunteer(volunteer_id)

    if success:
        await safe_edit_or_answer(
            callback.message,
            "✅ Volontyor muvaffaqiyatli o'chirildi!",
            reply_markup=get_admin_menu()
        )
    else:
        await safe_edit_or_answer(
            callback.message,
            "❌ Xatolik yuz berdi!",
            reply_markup=get_admin_menu()
        )

    await callback.answer()