from aiogram import Router, F
from aiogram.types import CallbackQuery

from database import Database
from keyboards import get_admin_menu, get_volunteers_list_keyboard, get_back_button
from utils import format_statistics, safe_edit_or_answer

router = Router()
db = Database()


@router.callback_query(F.data == "admin_statistics")
async def show_statistics_menu(callback: CallbackQuery):
    """Statistika menyusi"""
    buttons_data = [
        [("📊 Umumiy statistika", "stats_general")],
        [("👤 Bitta volontyor", "stats_volunteer")],
        [("🔙 Orqaga", "back_to_admin")]
    ]

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    buttons = [[InlineKeyboardButton(text=text, callback_data=data)] for row in buttons_data for text, data in row]
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    await safe_edit_or_answer(
        callback.message,
        "📊 <b>Statistika</b>\n\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=keyboard
    )
    await callback.answer()


@router.callback_query(F.data == "stats_general")
async def show_general_statistics(callback: CallbackQuery):
    """Umumiy statistikani ko'rsatish"""
    stats = db.get_volunteer_statistics()

    if not stats:
        await safe_edit_or_answer(
            callback.message,
            "❌ Statistika yo'q.",
            reply_markup=get_back_button()
        )
        await callback.answer()
        return

    text = format_statistics(stats)

    # Agar xabar juda uzun bo'lsa, faylga yozish
    if len(text) > 4000:
        await callback.message.answer(
            "📊 Statistika juda katta.\n"
            "Qisqacha versiya:",
            reply_markup=get_back_button()
        )

        # Qisqacha versiya
        short_text = "📊 <b>Qisqacha statistika:</b>\n\n"
        for i, stat in enumerate(stats[:10], 1):  # Faqat birinchi 10 ta
            short_text += f"{i}. {stat['familiya']} {stat['ism']}: "
            short_text += f"✅{stat['keldi']} ❌{stat['kelmadi']}\n"

        if len(stats) > 10:
            short_text += f"\n... va yana {len(stats) - 10} ta volontyor"

        await safe_edit_or_answer(
            callback.message,
            short_text,
            reply_markup=get_back_button()
        )
    else:
        await safe_edit_or_answer(
            callback.message,
            text,
            reply_markup=get_back_button()
        )

    await callback.answer()


@router.callback_query(F.data == "stats_volunteer")
async def select_volunteer_for_stats(callback: CallbackQuery):
    """Statistika uchun volontyorni tanlash"""
    volunteers = db.get_all_volunteers()

    if not volunteers:
        await safe_edit_or_answer(
            callback.message,
            "❌ Volontyorlar yo'q.",
            reply_markup=get_back_button()
        )
        await callback.answer()
        return

    await safe_edit_or_answer(
        callback.message,
        "👤 <b>Volontyor statistikasi</b>\n\n"
        "Volontyorni tanlang:",
        reply_markup=get_volunteers_list_keyboard(volunteers, "view_vol_stats")
    )
    await callback.answer()


@router.callback_query(F.data.startswith("view_vol_stats_"))
async def show_volunteer_statistics(callback: CallbackQuery):
    """Bitta volontyor statistikasini ko'rsatish"""
    volunteer_id = int(callback.data.split("_")[3])
    volunteer = db.get_volunteer_by_id(volunteer_id)

    if not volunteer:
        await callback.answer("❌ Volontyor topilmadi!", show_alert=True)
        return

    # Volontyor qatnashgan tadbirlar
    attendance = db.get_attendance_by_volunteer(volunteer_id)

    text = f"📊 <b>{volunteer['familiya']} {volunteer['ism']}</b>\n\n"

    if not attendance:
        text += "❌ Hali hech qaysi tadbirda qatnashmagan."
    else:
        text += "<b>Tadbirlar tarixi:</b>\n\n"

        for att in attendance:
            if att.get('reja_holati'):
                text += f"📅 <b>{att['nomi']}</b> ({att['sana']})\n"

                # Reja holati
                if att['reja_holati'] == 'boraman':
                    text += "   📝 Reja: ✅ Boraman\n"
                else:
                    text += "   📝 Reja: ❌ Bormayman\n"

                # Real holat
                if att.get('real_holat') == 'keldi':
                    text += "   ✅ Real: Keldi\n"
                elif att.get('real_holat') == 'kelmadi':
                    text += "   ❌ Real: Kelmadi\n"
                else:
                    text += "   ❔ Real: Belgilanmagan\n"

                text += "\n"

        # Umumiy statistika
        total_yes = sum(1 for a in attendance if a.get('reja_holati') == 'boraman')
        total_came = sum(1 for a in attendance if a.get('real_holat') == 'keldi')
        total_missed = sum(1 for a in attendance if a.get('real_holat') == 'kelmadi')

        text += "<b>Umumiy:</b>\n"
        text += f"📝 'Boraman' degan: {total_yes} marta\n"
        text += f"✅ Kelgan: {total_came} marta\n"
        text += f"❌ Kelmagan: {total_missed} marta\n"

        if total_yes > 0:
            percentage = (total_came / total_yes) * 100
            text += f"📈 Davomat foizi: {percentage:.1f}%"

    await safe_edit_or_answer(
        callback.message,
        text,
        reply_markup=get_back_button()
    )
    await callback.answer()