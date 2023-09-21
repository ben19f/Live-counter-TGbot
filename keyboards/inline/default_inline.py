from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton


def default_kb_inline(any_list=list(), reply_list=list):
    # Надо добавить ошибку если оветов будет больше или меньше кнопок
    keyboard = InlineKeyboardMarkup()
    if len(reply_list) == 0:
        for names in any_list:
            button = InlineKeyboardButton(text=names, callback_data=names)
            keyboard.add(button)
    else:
        for names, links in zip(any_list, reply_list):
            button = InlineKeyboardButton(text=names, callback_data=links)

            keyboard.add(button)
    return keyboard
