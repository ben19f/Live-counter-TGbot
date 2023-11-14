from loader import bot
from telegram_bot_calendar import DetailedTelegramCalendar, LSTEP
from states.user_state import Subscriber
from .default_inline import default_kb_inline


@bot.callback_query_handler(func=lambda query: query.data.endswith('change_birthday'))
def choice_birthday(call):
    calendar, step = DetailedTelegramCalendar(calendar_id=1).build()
    bot.edit_message_text(f'Выбери в календаре дату рождения\n'
                          f'Select {LSTEP[step]}', message_id=call.message.message_id, chat_id=call.message.chat.id,
                          reply_markup=calendar)

@bot.callback_query_handler(func=DetailedTelegramCalendar.func(calendar_id=1))
def get_date_birthday(c):
    result, key, step = DetailedTelegramCalendar(calendar_id=1).process(c.data)
    if not result and key:
        bot.edit_message_text(f"Select {LSTEP[step]}",
                              c.message.chat.id,
                              c.message.message_id,
                              reply_markup=key)
    elif result:
        bot.edit_message_text(f"Выбрана дата рождения: {result}",
                              c.message.chat.id,
                              c.message.message_id, reply_markup=default_kb_inline(['Изменить', 'Продолжить'], ['change_birthday', f'{result}-birthday_date']))
