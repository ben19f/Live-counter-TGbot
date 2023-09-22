from loader import bot
from telebot.types import Message, CallbackQuery
from telegram_bot_calendar import DetailedTelegramCalendar, LSTEP
from keyboards.inline.default_inline import default_kb_inline
from states.soldier_state import Soldier
from database.botinfo_interaction import add_subscriber, update_subscriber_info


@bot.callback_query_handler(func=lambda query: query.data == 'finish_date')
def get_user_data(call: CallbackQuery):
    bot.set_state(call.from_user.id, Soldier)
    with bot.retrieve_data(call.from_user.id) as data:
        data['soldier_id'] = call.from_user.id
        data['soldier_nickname'] = call.from_user.username
        data['subscribe_date'] = call.message.date

        add_subscriber(data['soldier_id'], data['soldier_nickname'], data['subscribe_date'])
    calendar, step = DetailedTelegramCalendar(calendar_id=1).build()
    bot.edit_message_text(f'Выбери в календаре дату увольнения\n'
                          f'Select {LSTEP[step]}', message_id=call.message.message_id, chat_id=call.message.chat.id,
                          reply_markup=calendar)


@bot.callback_query_handler(func=DetailedTelegramCalendar.func(calendar_id=1))
def get_date_dismissal(c):
    result, key, step = DetailedTelegramCalendar(calendar_id=1).process(c.data)
    if not result and key:
        bot.edit_message_text(f"Select {LSTEP[step]}",
                              c.message.chat.id,
                              c.message.message_id,
                              reply_markup=key)
    elif result:
        with bot.retrieve_data(c.from_user.id) as data:
            data['date_dismissal'] = result
        bot.edit_message_text(f"Выбрана дата демобилизации: {result}",
                              c.message.chat.id,
                              c.message.message_id)

        bot.send_message(c.message.chat.id, 'На сколько тебя призвали?',
                         reply_markup=default_kb_inline(['Пол года', 'Год', 'Полтора года', 'Два года'],
                                                        ['183-days', '365-days', '547-days', '730-days']))


@bot.callback_query_handler(func=lambda query: query.data.endswith('-days'))
def get_period_type(call: CallbackQuery):
    with bot.retrieve_data(call.from_user.id) as data:
        data['period_type'] = call.data[0:-5]
        update_subscriber_info(data['soldier_id'], data['date_dismissal'], data['period_type'])

    bot.edit_message_text("Данные записаны!", message_id=call.message.message_id,
                          chat_id=call.message.chat.id, reply_markup=None)
    bot.send_message(call.from_user.id, 'Теперь можешь нажимать на кнопку',
                     reply_markup=default_kb_inline(['Сколько дедушке осталось?'], ['print result']))
