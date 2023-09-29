from loader import bot
from telebot.types import Message, CallbackQuery
from telegram_bot_calendar import DetailedTelegramCalendar, LSTEP
from keyboards.inline.default_inline import default_kb_inline
from states.user_state import Subscriber
from database.botinfo_interaction import add_subscriber, update_subscriber_info


@bot.callback_query_handler(func=lambda query: query.data == 'birthday_date')
def get_user_data(call: CallbackQuery):
    bot.set_state(call.from_user.id, Subscriber)
    with bot.retrieve_data(call.from_user.id) as data:
        data['user_id'] = call.from_user.id
        data['user_nickname'] = call.from_user.username
        data['subscribe_date'] = call.message.date

        add_subscriber(data['user_id'], data['user_nickname'], data['subscribe_date'])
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
        with bot.retrieve_data(c.from_user.id) as data:
            data['birthday_date'] = result
        bot.edit_message_text(f"Выбрана дата рождения: {result}",
                              c.message.chat.id,
                              c.message.message_id)

        bot.send_message(c.message.chat.id, 'во сколько ты родился? (если нажать "пропустить" будет указано время 00:01)',
                         reply_markup=default_kb_inline(['выбор времени'], ['00:01']))


@bot.callback_query_handler(func=lambda query: query.data.endswith('-time'))
def get_birthtime(call: CallbackQuery):
    with bot.retrieve_data(call.from_user.id) as data:
        data['birthtime'] = call.data[0:-5]
        update_subscriber_info(data['user_id'], data['birthday_date'], data['birthtime'])

    bot.edit_message_text("Данные записаны!", message_id=call.message.message_id,
                          chat_id=call.message.chat.id, reply_markup=None)
    bot.send_message(call.from_user.id, 'Теперь можешь нажимать на кнопку',
                     reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print result']))
