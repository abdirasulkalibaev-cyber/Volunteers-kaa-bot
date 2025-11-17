from datetime import datetime
from typing import Dict
from aiogram.types import Message


async def safe_edit_or_answer(message: Message, text: str, **kwargs):
    """Xabarni xavfsiz tahrirlash yoki yangi xabar yuborish"""
    try:
        await message.edit_text(text, **kwargs)
    except Exception:
        # Agar tahrirlash mumkin bo'lmasa, yangi xabar yuborish
        await message.answer(text, **kwargs)


def format_volunteer_info(volunteer: Dict) -> str:
    """Volontyor ma'lumotlarini formatlash"""
    tug_sana = f"{volunteer.get('tugilgan_kun', '?')}.{volunteer.get('tugilgan_oy', '?')}.{volunteer.get('tugilgan_yil', '?')}"

    info = f"""
👤 <b>{volunteer.get('familiya', '')} {volunteer.get('ism', '')}</b>

📝 Otasining ismi: {volunteer.get('otasining_ismi', 'kiritilmagan')}
🎂 Tug'ilgan sana: {tug_sana}
🎓 O'qish joyi: {volunteer.get('oqish_joyi', 'kiritilmagan')}
📱 Telefon: {volunteer.get('telefon', 'kiritilmagan')}
🆔 Telegram ID: {volunteer.get('tg_id', 'kiritilmagan')}
    """
    return info.strip()


def format_event_info(event: Dict) -> str:
    """Tadbir ma'lumotlarini formatlash"""
    status_text = "🟢 Ochiq" if event['status'] == 'open' else "🔴 Yopiq"

    info = f"""
📅 <b>{event['nomi']}</b>

📆 Sana: {event['sana']}
📊 Holat: {status_text}
    """
    return info.strip()


def format_attendance_list(attendance_data: list, event_name: str) -> str:
    """Qatnashish ro'yxatini formatlash"""
    text = f"📋 <b>{event_name}</b> tadbiriga qatnashish:\n\n"

    # Boraman deyganlar
    boraman = [a for a in attendance_data if a.get('reja_holati') == 'boraman']
    if boraman:
        text += "✅ <b>Boraman:</b>\n"
        for i, a in enumerate(boraman, 1):
            real_status = ""
            if a.get('real_holat') == 'keldi':
                real_status = " ✅"
            elif a.get('real_holat') == 'kelmadi':
                real_status = " ❌"

            text += f"{i}. {a['familiya']} {a['ism']}{real_status}\n"
        text += "\n"

    # Bormayman deyganlar
    bormayman = [a for a in attendance_data if a.get('reja_holati') == 'bormayman']
    if bormayman:
        text += "❌ <b>Bormayman:</b>\n"
        for i, a in enumerate(bormayman, 1):
            text += f"{i}. {a['familiya']} {a['ism']}\n"
        text += "\n"

    # Javob bermaganlar
    no_response = [a for a in attendance_data if not a.get('reja_holati')]
    if no_response:
        text += "❔ <b>Javob bermagan:</b>\n"
        for i, a in enumerate(no_response, 1):
            text += f"{i}. {a['familiya']} {a['ism']}\n"

    return text


def format_statistics(stats: list) -> str:
    """Statistikani formatlash"""
    text = "📊 <b>Volontyorlar statistikasi:</b>\n\n"

    for i, stat in enumerate(stats, 1):
        text += f"{i}. <b>{stat['familiya']} {stat['ism']}</b>\n"
        text += f"   📝 Reja: {stat['reja_boraman']} marta\n"
        text += f"   ✅ Keldi: {stat['keldi']} marta\n"
        text += f"   ❌ Kelmadi: {stat['kelmadi']} marta\n"

        # Foiz hisoblash
        if stat['reja_boraman'] > 0:
            percentage = (stat['keldi'] / stat['reja_boraman']) * 100
            text += f"   📈 Davomat: {percentage:.1f}%\n"

        text += "\n"

    return text


def validate_date(date_str: str) -> bool:
    """Sanani tekshirish (YYYY-MM-DD formatida)"""
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def validate_phone(phone: str) -> bool:
    """Telefon raqamini tekshirish"""
    # Oddiy tekshirish: faqat raqamlar va +
    cleaned = phone.replace('+', '').replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
    return cleaned.isdigit() and len(cleaned) >= 9


def validate_day(day: str) -> bool:
    """Kunni tekshirish (1-31)"""
    try:
        d = int(day)
        return 1 <= d <= 31
    except ValueError:
        return False


def validate_month(month: str) -> bool:
    """Oyni tekshirish (1-12)"""
    try:
        m = int(month)
        return 1 <= m <= 12
    except ValueError:
        return False


def validate_year(year: str) -> bool:
    """Yilni tekshirish (1950-2020)"""
    try:
        y = int(year)
        return 1950 <= y <= 2020
    except ValueError:
        return False