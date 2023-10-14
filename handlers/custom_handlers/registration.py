from loader import bot
from telebot.types import Message, CallbackQuery
from telegram_bot_calendar import DetailedTelegramCalendar, LSTEP
from keyboards.inline.default_inline import default_kb_inline
from states.user_state import Subscriber
from database.botinfo_interaction import add_subscriber, update_subscriber_info


@bot.callback_query_handler(func=lambda query: query.data == 'birthday_date')
def get_user_data(call: CallbackQuery):
    bot.set_state(call.from_user.id, Subscriber.birthday_date)
    with bot.retrieve_data(call.from_user.id) as data:
        data['subscriber_id'] = call.from_user.id
        data['subscriber_nickname'] = call.from_user.username
        data['subscribe_date'] = call.message.date

        add_subscriber(data['subscriber_id'], data['subscriber_nickname'], data['subscribe_date'])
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

        # bot.send_message(c.message.chat.id, 'во сколько ты родился? (если нажать "пропустить" будет указано время 00:01)',
        #                  reply_markup=default_kb_inline(['пропустить'], ['00:01-time']))
        bot.send_message(c.message.chat.id,
                         'выбери свой часовой пояс, (если нажать "пропустить" будет указан +03:00 "Москва")',
                         reply_markup=default_kb_inline(['UTC+2:00 - Калининград', 'UTC+3:00 - Москва', 'UTC+4:00 - Самара',
                                                         'UTC+5:00 - Екатеринбург', 'UTC+6:00 - Омск', 'UTC+7:00 - Красноярск',
                                                         'UTC+8:00 - Иркутск', 'UTC+9:00 - Якутия', 'UTC+10:00 - Владивосток',
                                                         'UTC+11:00 - Магадан', 'UTC+12:00 - Камчатка', 'пропустить'],
                                                        ['Europe/Kaliningrad-timezone', 'Europe/Moscow-timezone', 'Europe/Samara-timezone','Asia/Yekaterinburg-timezone',
                                                         'Asia/Omsk-timezone', 'Asia/Krasnoyarsk-timezone', 'Asia/Irkutsk-timezone', 'Asia/Yakutsk-timezone',
                                                         'Asia/Vladivostok-timezone', 'Asia/Magadan-timezone', 'Asia/Kamchatka-timezone', 'Europe/Moscow-timezone']))

# @bot.callback_query_handler(func=lambda query: query.data.endswith('-time'))
# def get_birthtime(call: CallbackQuery):
#     with bot.retrieve_data(call.from_user.id) as data:
#         data['birth_time'] = call.data[0:-5]
#         update_subscriber_info(data['subscriber_id'], data['birthday_date'], data['birth_time'])
#
#     bot.edit_message_text("Данные записаны!", message_id=call.message.message_id,
#                           chat_id=call.message.chat.id, reply_markup=None)
#     bot.send_message(call.from_user.id, 'Теперь можешь нажимать на кнопку',
#                      reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print result']))

@bot.callback_query_handler(func=lambda query: query.data.endswith('-timezone'))
def get_timezone(call: CallbackQuery):
    with bot.retrieve_data(call.from_user.id) as data:
        data['timezone'] = call.data[0:-9]
        update_subscriber_info(data['subscriber_id'], data['birthday_date'], data['timezone'])

    bot.edit_message_text("Данные записаны!", message_id=call.message.message_id,
                          chat_id=call.message.chat.id, reply_markup=None)
    bot.send_message(call.from_user.id, 'Теперь можешь нажимать на кнопку',
                     reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print result']))