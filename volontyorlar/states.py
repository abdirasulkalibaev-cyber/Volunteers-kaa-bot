from aiogram.fsm.state import State, StatesGroup


class AddVolunteerStates(StatesGroup):
    """Volontyor qo'shish uchun holatlar"""
    ism = State()
    familiya = State()
    otasining_ismi = State()
    tugilgan_kun = State()
    tugilgan_oy = State()
    tugilgan_yil = State()
    oqish_joyi = State()
    telefon = State()
    rasm = State()
    tg_id = State()


class CreateEventStates(StatesGroup):
    """Tadbir yaratish uchun holatlar"""
    nomi = State()
    sana = State()