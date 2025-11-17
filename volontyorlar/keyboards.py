from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Dict


def get_admin_menu() -> InlineKeyboardMarkup:
    """Admin asosiy menyusi"""
    buttons = [
        [InlineKeyboardButton(text="➕ Volontyor qo'shish", callback_data="admin_add_volunteer")],
        [InlineKeyboardButton(text="🗑 Volontyor o'chirish", callback_data="admin_delete_volunteer")],
        [InlineKeyboardButton(text="📅 Tadbir yaratish", callback_data="admin_create_event")],
        [InlineKeyboardButton(text="❓ Kimlar boradi?", callback_data="admin_who_coming")],
        [InlineKeyboardButton(text="📋 Tadbirlar ro'yxati", callback_data="admin_events_list")],
        [InlineKeyboardButton(text="✅ Ishtirok belgilash", callback_data="admin_mark_attendance")],
        [InlineKeyboardButton(text="📊 Statistika", callback_data="admin_statistics")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_volunteer_response_keyboard(event_id: int) -> InlineKeyboardMarkup:
    """Volontyor uchun javob tugmalari (boraman/bormayman)"""
    buttons = [
        [InlineKeyboardButton(text="✅ Boraman", callback_data=f"response_yes_{event_id}")],
        [InlineKeyboardButton(text="❌ Bormayman", callback_data=f"response_no_{event_id}")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_volunteers_list_keyboard(volunteers: List[Dict], action_prefix: str) -> InlineKeyboardMarkup:
    """Volontyorlar ro'yxati tugmalari"""
    buttons = []
    for vol in volunteers:
        full_name = f"{vol['familiya']} {vol['ism']}"
        buttons.append([
            InlineKeyboardButton(
                text=full_name,
                callback_data=f"{action_prefix}_{vol['id']}"
            )
        ])

    buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_admin")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_events_list_keyboard(events: List[Dict], action_prefix: str) -> InlineKeyboardMarkup:
    """Tadbirlar ro'yxati tugmalari"""
    buttons = []
    for event in events:
        status_emoji = "🟢" if event['status'] == 'open' else "🔴"
        buttons.append([
            InlineKeyboardButton(
                text=f"{status_emoji} {event['nomi']} ({event['sana']})",
                callback_data=f"{action_prefix}_{event['id']}"
            )
        ])

    buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_admin")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_attendance_keyboard(volunteer_id: int, event_id: int, current_status: str) -> InlineKeyboardMarkup:
    """Ishtirok belgilash tugmalari"""
    buttons = [
        [InlineKeyboardButton(
            text="✅ Keldi" if current_status == "keldi" else "☑️ Keldi",
            callback_data=f"mark_present_{event_id}_{volunteer_id}"
        )],
        [InlineKeyboardButton(
            text="❌ Kelmadi" if current_status == "kelmadi" else "☐ Kelmadi",
            callback_data=f"mark_absent_{event_id}_{volunteer_id}"
        )],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_confirm_delete_keyboard(volunteer_id: int) -> InlineKeyboardMarkup:
    """O'chirishni tasdiqlash tugmasi"""
    buttons = [
        [
            InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data=f"confirm_delete_{volunteer_id}"),
            InlineKeyboardButton(text="❌ Yo'q", callback_data="back_to_admin")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_back_button() -> InlineKeyboardMarkup:
    """Orqaga qaytish tugmasi"""
    buttons = [[InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_admin")]]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_cancel_button() -> InlineKeyboardMarkup:
    """Bekor qilish tugmasi"""
    buttons = [[InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")]]
    return InlineKeyboardMarkup(inline_keyboard=buttons)