from loader import bot
from telebot.types import Message, CallbackQuery
from keyboards.inline.default_inline import default_kb_inline
from keyboards.inline.timezones_inline import timezones_keyboard
from states.user_state import Subscriber
from keyboards.inline.calendar_inline import choice_birthday
from database.botinfo_interaction import add_subscriber, update_subscriber_info, get_cell_value
import pytz


@bot.callback_query_handler(func=lambda query: query.data == 'start_registration')
def registration(call: CallbackQuery):
    """
    Обработчкик нажатой кнопки 'birthday_date'
    выполняет регистрацию юзера в БД

    получает от юзера исходные данные:
    - user_id
    - tg_id
    - текущее время

    заносит их в таблицу
    """

    # Добавить получение телефона и других открытых данных если такие остались
    add_subscriber(call.from_user.to_dict())
    bot.send_message(call.message.chat.id,
                     'выбери свой часовой пояс, (если нажать "пропустить" будет указан +03:00 "Москва")',
                     reply_markup=timezones_keyboard())

@bot.callback_query_handler(func=lambda query: query.data.endswith('-timezone'))
def get_timezone(call: CallbackQuery):
    update_subscriber_info(call.from_user.id, timezone=call.data[0:-9])
    choice_birthday(call)

@bot.callback_query_handler(func=lambda query: query.data.endswith('-birthday_date'))
def get_birthday_date(call: CallbackQuery):
    '''
    Это задел под вопрос о времени рождения
    '''
    birth_time = '00-00-01'
    get_birthday_time(call, birth_time)


@bot.callback_query_handler(func=lambda query: query.data.endswith('-birth_time'))
def get_birthday_time(call: CallbackQuery, birth_time: str):
    date_format = "%Y-%m-%d-%H-%M-%S"
    birthday_date = call.data[0:-13]
    full_date = birthday_date + birth_time
    timezone_str = get_cell_value('timezone').get('timezone')
    # Преобразование строки в объект datetime
    date_object = datetime.strptime(date_string, date_format)

    # Определение часового пояса
    timezone = pytz.timezone(timezone_str)

    # Преобразование объекта datetime в объект datetime с учетом часового пояса
    localized_date_object = timezone.localize(date_object)

    # Получение timestamp
    timestamp = int(localized_date_object.timestamp())
    print()
    # birthday_timestamp =
    update_subscriber_info(call.from_user.id, birthday_date=full_date)


# def get_birthday()

# choice_birthday(call)
# @bot.callback_query_handler(func=DetailedTelegramCalendar.func(calendar_id=1))
# def get_date_birthday(c):
#     result, key, step = DetailedTelegramCalendar(calendar_id=1).process(c.data)
#     if not result and key:
#         bot.edit_message_text(f"Select {LSTEP[step]}",
#                               c.message.chat.id,
#                               c.message.message_id,
#                               reply_markup=key)
#     elif result:
#         with bot.retrieve_data(c.from_user.id) as data:
#             data['birthday_date'] = result
#         bot.edit_message_text(f"Выбрана дата рождения: {result}",
#                               c.message.chat.id,
#                               c.message.message_id)



# @bot.callback_query_handler(func=lambda query: query.data.endswith('-timezone'))
# def get_timezone(call: CallbackQuery):
#     with bot.retrieve_data(call.from_user.id) as data:
#         data['timezone'] = call.data[0:-9]
#         update_subscriber_info(data['subscriber_id'], birthday_date=data['birthday_date'], timezone=data['timezone'] , birth_time='00:01')
#
#     bot.edit_message_text("Данные записаны!", message_id=call.message.message_id,
#                           chat_id=call.message.chat.id, reply_markup=None)
#     bot.send_message(call.from_user.id, 'Теперь можешь нажимать на кнопку',
#                      reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print result']))