from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import Database
from keyboards import (
    get_cancel_button,
    get_admin_menu,
    get_events_list_keyboard,
    get_volunteer_response_keyboard,
    get_back_button
)
from states import CreateEventStates
from utils import validate_date, format_event_info, format_attendance_list, safe_edit_or_answer

router = Router()
db = Database()


# ===== TADBIR YARATISH =====

@router.callback_query(F.data == "admin_create_event")
async def start_create_event(callback: CallbackQuery, state: FSMContext):
    """Tadbir yaratishni boshlash"""
    await state.set_state(CreateEventStates.nomi)

    await safe_edit_or_answer(
        callback.message,
        "📅 <b>Yangi tadbir yaratish</b>\n\n"
        "Tadbir <b>nomini</b> kiriting:",
        reply_markup=get_cancel_button()
    )
    await callback.answer()


@router.message(CreateEventStates.nomi)
async def process_event_name(message: Message, state: FSMContext):
    """Tadbir nomini qabul qilish"""
    await state.update_data(nomi=message.text.strip())
    await state.set_state(CreateEventStates.sana)

    await message.answer(
        "Tadbir <b>sanasini</b> kiriting\n"
        "Format: <code>YYYY-MM-DD</code>\n"
        "Masalan: <code>2025-12-31</code>",
        reply_markup=get_cancel_button()
    )


@router.message(CreateEventStates.sana)
async def process_event_date(message: Message, state: FSMContext):
    """Tadbir sanasini qabul qilish va saqlash"""
    if not validate_date(message.text.strip()):
        await message.answer(
            "❌ Noto'g'ri format!\n"
            "Format: <code>YYYY-MM-DD</code>\n"
            "Masalan: <code>2025-12-31</code>"
        )
        return

    data = await state.get_data()
    event_id = db.create_event(data['nomi'], message.text.strip())
    event = db.get_event_by_id(event_id)

    text = "✅ <b>Tadbir muvaffaqiyatli yaratildi!</b>\n\n"
    text += format_event_info(event)

    await message.answer(
        text,
        reply_markup=get_admin_menu()
    )
    await state.clear()


# ===== TADBIRLAR RO'YXATI =====

@router.callback_query(F.data == "admin_events_list")
async def show_events_list(callback: CallbackQuery):
    """Tadbirlar ro'yxatini ko'rsatish"""
    events = db.get_all_events()

    if not events:
        await safe_edit_or_answer(
            callback.message,
            "❌ Hozircha tadbirlar yo'q.",
            reply_markup=get_admin_menu()
        )
        await callback.answer()
        return

    await safe_edit_or_answer(
        callback.message,
        "📋 <b>Tadbirlar ro'yxati</b>\n\n"
        "Tadbir haqida ma'lumot olish uchun tanlang:",
        reply_markup=get_events_list_keyboard(events, "view_event")
    )
    await callback.answer()


@router.callback_query(F.data.startswith("view_event_"))
async def view_event_details(callback: CallbackQuery):
    """Tadbir tafsilotlarini ko'rsatish"""
    event_id = int(callback.data.split("_")[2])
    event = db.get_event_by_id(event_id)

    if not event:
        await callback.answer("❌ Tadbir topilmadi!", show_alert=True)
        return

    # Qatnashish ma'lumotlarini olish
    attendance_data = db.get_event_attendance(event_id)

    text = format_event_info(event) + "\n\n"
    text += format_attendance_list(attendance_data, event['nomi'])

    await safe_edit_or_answer(
        callback.message,
        text,
        reply_markup=get_back_button()
    )
    await callback.answer()


# ===== KIMLAR BORADI SO'ROV =====

@router.callback_query(F.data == "admin_who_coming")
async def select_event_for_survey(callback: CallbackQuery):
    """So'rov yuborish uchun tadbir tanlash"""
    events = db.get_all_events()

    if not events:
        await safe_edit_or_answer(
            callback.message,
            "❌ Hozircha tadbirlar yo'q.\n"
            "Avval tadbir yarating.",
            reply_markup=get_admin_menu()
        )
        await callback.answer()
        return

    # Faqat ochiq tadbirlar
    open_events = [e for e in events if e['status'] == 'open']

    if not open_events:
        await safe_edit_or_answer(
            callback.message,
            "❌ Ochiq tadbirlar yo'q.",
            reply_markup=get_admin_menu()
        )
        await callback.answer()
        return

    await safe_edit_or_answer(
        callback.message,
        "❓ <b>Kimlar boradi so'rov</b>\n\n"
        "Qaysi tadbir uchun so'rov yubormoqchisiz?",
        reply_markup=get_events_list_keyboard(open_events, "survey_event")
    )
    await callback.answer()


@router.callback_query(F.data.startswith("survey_event_"))
async def send_survey_to_volunteers(callback: CallbackQuery):
    """Volontyorlarga so'rov yuborish"""
    event_id = int(callback.data.split("_")[2])
    event = db.get_event_by_id(event_id)

    if not event:
        await callback.answer("❌ Tadbir topilmadi!", show_alert=True)
        return

    volunteers = db.get_all_volunteers()

    if not volunteers:
        await safe_edit_or_answer(
            callback.message,
            "❌ Volontyorlar ro'yxati bo'sh.",
            reply_markup=get_admin_menu()
        )
        await callback.answer()
        return

    # Bot obyektini olish
    bot: Bot = callback.bot

    sent_count = 0
    failed_count = 0

    # Har bir volontyorga xabar yuborish
    for vol in volunteers:
        if not vol.get('tg_id'):
            failed_count += 1
            continue

        try:
            text = f"📅 <b>{event['nomi']}</b>\n\n"
            text += f"📆 Sana: {event['sana']}\n\n"
            text += "Siz bu tadbirga qatnashasizmi?"

            await bot.send_message(
                chat_id=vol['tg_id'],
                text=text,
                reply_markup=get_volunteer_response_keyboard(event_id)
            )
            sent_count += 1
        except Exception as e:
            failed_count += 1
            print(f"Xatolik {vol['ism']} {vol['familiya']}: {e}")

    result_text = f"✅ So'rov yuborildi!\n\n"
    result_text += f"📤 Yuborildi: {sent_count} ta\n"
    if failed_count > 0:
        result_text += f"❌ Yuborilmadi: {failed_count} ta"

    await safe_edit_or_answer(
        callback.message,
        result_text,
        reply_markup=get_admin_menu()
    )
    await callback.answer()


# ===== VOLONTYORLAR JAVOBI =====

@router.callback_query(F.data.startswith("response_yes_"))
async def volunteer_response_yes(callback: CallbackQuery):
    """Volontyor "Boraman" javobi"""
    event_id = int(callback.data.split("_")[2])
    volunteer = db.get_volunteer_by_tg_id(callback.from_user.id)

    if not volunteer:
        await callback.answer("❌ Siz tizimda ro'yxatdan o'tmagansiz!", show_alert=True)
        return

    event = db.get_event_by_id(event_id)
    if not event:
        await callback.answer("❌ Tadbir topilmadi!", show_alert=True)
        return

    db.set_plan_status(event_id, volunteer['id'], 'boraman')

    await callback.message.edit_text(
        f"✅ Rahmat! Sizning javobingiz qabul qilindi.\n\n"
        f"📅 Tadbir: <b>{event['nomi']}</b>\n"
        f"📆 Sana: {event['sana']}\n\n"
        f"Javobingiz: <b>Boraman</b> ✅"
    )
    await callback.answer("✅ Javobingiz qabul qilindi!")


@router.callback_query(F.data.startswith("response_no_"))
async def volunteer_response_no(callback: CallbackQuery):
    """Volontyor "Bormayman" javobi"""
    event_id = int(callback.data.split("_")[2])
    volunteer = db.get_volunteer_by_tg_id(callback.from_user.id)

    if not volunteer:
        await callback.answer("❌ Siz tizimda ro'yxatdan o'tmagansiz!", show_alert=True)
        return

    event = db.get_event_by_id(event_id)
    if not event:
        await callback.answer("❌ Tadbir topilmadi!", show_alert=True)
        return

    db.set_plan_status(event_id, volunteer['id'], 'bormayman')

    await callback.message.edit_text(
        f"✅ Rahmat! Sizning javobingiz qabul qilindi.\n\n"
        f"📅 Tadbir: <b>{event['nomi']}</b>\n"
        f"📆 Sana: {event['sana']}\n\n"
        f"Javobingiz: <b>Bormayman</b> ❌"
    )
    await callback.answer("✅ Javobingiz qabul qilindi!")