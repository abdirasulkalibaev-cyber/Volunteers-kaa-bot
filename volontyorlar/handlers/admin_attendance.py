from aiogram import Router, F
from aiogram.types import CallbackQuery

from database import Database
from keyboards import (
    get_admin_menu,
    get_events_list_keyboard,
    get_attendance_keyboard,
    get_back_button
)
from utils import format_event_info, safe_edit_or_answer

router = Router()
db = Database()


@router.callback_query(F.data == "admin_mark_attendance")
async def select_event_for_attendance(callback: CallbackQuery):
    """Ishtirok belgilash uchun tadbir tanlash"""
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
        "✅ <b>Ishtirok belgilash</b>\n\n"
        "Qaysi tadbir uchun belgilash kerak?",
        reply_markup=get_events_list_keyboard(events, "mark_event")
    )
    await callback.answer()


@router.callback_query(F.data.startswith("mark_event_"))
async def show_volunteers_for_attendance(callback: CallbackQuery):
    """Tadbir uchun volontyorlarni ko'rsatish"""
    event_id = int(callback.data.split("_")[2])
    event = db.get_event_by_id(event_id)

    if not event:
        await callback.answer("❌ Tadbir topilmadi!", show_alert=True)
        return

    # Faqat "boraman" degan volontyorlar
    attendance_data = db.get_event_attendance(event_id)
    coming_volunteers = [a for a in attendance_data if a.get('reja_holati') == 'boraman']

    if not coming_volunteers:
        await safe_edit_or_answer(
            callback.message,
            f"❌ <b>{event['nomi']}</b> tadbiriga\n"
            "hech kim 'boraman' demagan.",
            reply_markup=get_back_button()
        )
        await callback.answer()
        return

    # Har bir volontyor uchun tugmalar
    text = f"✅ <b>Ishtirok belgilash</b>\n\n"
    text += format_event_info(event) + "\n\n"
    text += "Har bir volontyor yonida 'Keldi' yoki 'Kelmadi' ni bosing:\n\n"

    for vol in coming_volunteers:
        status_icon = ""
        if vol.get('real_holat') == 'keldi':
            status_icon = " ✅"
        elif vol.get('real_holat') == 'kelmadi':
            status_icon = " ❌"

        text += f"• {vol['familiya']} {vol['ism']}{status_icon}\n"

    # Saqlaymiz va callback_data orqali yuboramiz
    await safe_edit_or_answer(callback.message, text)

    # Har bir volontyor uchun alohida xabar yuborish
    for vol in coming_volunteers:
        status_text = "Belgilanmagan"
        if vol.get('real_holat') == 'keldi':
            status_text = "✅ Keldi"
        elif vol.get('real_holat') == 'kelmadi':
            status_text = "❌ Kelmadi"

        vol_text = f"👤 <b>{vol['familiya']} {vol['ism']}</b>\n"
        vol_text += f"📊 Holat: {status_text}"

        await callback.message.answer(
            vol_text,
            reply_markup=get_attendance_keyboard(
                vol['volunteer_id'],
                event_id,
                vol.get('real_holat', 'belgilanmagan')
            )
        )

    # Orqaga qaytish tugmasi
    await callback.message.answer(
        "Barcha volontyorlar yuqorida.",
        reply_markup=get_back_button()
    )

    await callback.answer()


@router.callback_query(F.data.startswith("mark_present_"))
async def mark_volunteer_present(callback: CallbackQuery):
    """Volontyorni 'keldi' deb belgilash"""
    parts = callback.data.split("_")
    event_id = int(parts[2])
    volunteer_id = int(parts[3])

    db.set_real_status(event_id, volunteer_id, 'keldi')

    # Xabarni yangilash
    volunteer = db.get_volunteer_by_id(volunteer_id)
    vol_text = f"👤 <b>{volunteer['familiya']} {volunteer['ism']}</b>\n"
    vol_text += f"📊 Holat: ✅ Keldi"

    await callback.message.edit_text(
        vol_text,
        reply_markup=get_attendance_keyboard(volunteer_id, event_id, 'keldi')
    )

    await callback.answer("✅ Keldi deb belgilandi!")


@router.callback_query(F.data.startswith("mark_absent_"))
async def mark_volunteer_absent(callback: CallbackQuery):
    """Volontyorni 'kelmadi' deb belgilash"""
    parts = callback.data.split("_")
    event_id = int(parts[2])
    volunteer_id = int(parts[3])

    db.set_real_status(event_id, volunteer_id, 'kelmadi')

    # Xabarni yangilash
    volunteer = db.get_volunteer_by_id(volunteer_id)
    vol_text = f"👤 <b>{volunteer['familiya']} {volunteer['ism']}</b>\n"
    vol_text += f"📊 Holat: ❌ Kelmadi"

    await callback.message.edit_text(
        vol_text,
        reply_markup=get_attendance_keyboard(volunteer_id, event_id, 'kelmadi')
    )

    await callback.answer("❌ Kelmadi deb belgilandi!")