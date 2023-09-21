from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from telebot import types

def default_kb(list_buttons) -> ReplyKeyboardMarkup:
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for button_name in list_buttons:
        item = types.KeyboardButton(text=f"{button_name}")
        keyboard.add(item)
    return keyboard
