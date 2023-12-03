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
