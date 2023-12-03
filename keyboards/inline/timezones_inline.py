# Сейчас тут шаблон дефолтной, надо сделать в несколько рядов и добавить все существующие пояса
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton


def default_kb_inline(button_names: list, reply_list: list):
    """
    Выводит на экран клавиатуру.
    :param button_names: Список названий кнопок.
    :param reply_list: Список значений которые возвращают кнопки.
    :return: Клавиатура из полученных кнопок.
    """
    # Надо добавить ошибку если ответов(reply) будет больше или меньше кнопок
    keyboard = InlineKeyboardMarkup()
    if len(reply_list) == 0:
        for names in button_names:
            button = InlineKeyboardButton(text=names, callback_data=names)
            keyboard.add(button)
    else:
        for names, links in zip(button_names, reply_list):
            button = InlineKeyboardButton(text=names, callback_data=links)
            keyboard.add(button)
    return keyboard




def timezones_keyboard():
    return default_kb_inline(['UTC+2:00 - Калининград', 'UTC+3:00 - Москва', 'UTC+4:00 - Самара',
                                                     'UTC+5:00 - Екатеринбург', 'UTC+6:00 - Омск', 'UTC+7:00 - Красноярск',
                                                     'UTC+8:00 - Иркутск', 'UTC+9:00 - Якутия', 'UTC+10:00 - Владивосток',
                                                     'UTC+11:00 - Магадан', 'UTC+12:00 - Камчатка', 'пропустить'],
                                                    ['Europe/Kaliningrad-timezone', 'Europe/Moscow-timezone', 'Europe/Samara-timezone','Asia/Yekaterinburg-timezone',
                                                     'Asia/Omsk-timezone', 'Asia/Krasnoyarsk-timezone', 'Asia/Irkutsk-timezone', 'Asia/Yakutsk-timezone',
                                                     'Asia/Vladivostok-timezone', 'Asia/Magadan-timezone', 'Asia/Kamchatka-timezone', 'Europe/Moscow-timezone'])