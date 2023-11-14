from loader import bot
from telebot.types import Message, CallbackQuery
from keyboards.inline.default_inline import default_kb_inline
from keyboards.inline.timezones_inline import timezones_keyboard
from states.user_state import Subscriber
from keyboards.inline.calendar_inline import choice_birthday
from database.botinfo_interaction import add_subscriber, update_subscriber_info, get_cell_value
import pytz
from datetime import datetime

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
    """
    Хендлер получает таймзону, заносит в БД, вызывает клавиатуру выбора ДР
    """
    # print(f'функция get_timezone получила {call.data}, в БД занесу текст: {call.data[0:-9]}')
    update_subscriber_info(call.from_user.id, timezone=call.data[0:-9])
    choice_birthday(call)

@bot.callback_query_handler(func=lambda query: query.data.endswith('-birthday_date'))
def get_birthday_date(call: CallbackQuery):
    '''
    Это задел под вопрос о времени рождения
    сейчас получает дату рождения
    "2018-10-12"
    и передает в следующую функцию строку дата+время (
    "2018-10-12-00-00-01"
    '''
    birth_time = '00-00-01'
    birthday_date = call.data[0:-13]
    birth_datetime = birthday_date + birth_time
    get_birthday_datetime(call, birth_datetime)


@bot.callback_query_handler(func=lambda query: query.data.endswith('-birth_datetime'))
def get_birthday_datetime(call: CallbackQuery, birth_datetime: str):
    """
    Функция получает строку дата+время (
    '2018-10-12-00-00-01'
    получает из бд часовой пояс
    преобразует дату рождения в тайм штамп с учетом часового пояса
    заносит дату рождения в БД
    """
    date_format = "%Y-%m-%d-%H-%M-%S"
    timezone_str = get_cell_value(call.from_user.id, 'timezone').get('timezone')
    # Определение часового пояса
    timezone = pytz.timezone(timezone_str)
    # Преобразование строки в объект datetime
    date_object = datetime.strptime(birth_datetime, date_format)
    # Преобразование объекта datetime в объект datetime с учетом часового пояса
    localized_date_object = timezone.localize(date_object)
    # Получение timestamp
    timestamp_birth_datetime = int(localized_date_object.timestamp())
    # записываю дату рождения в таблицу
    update_subscriber_info(call.from_user.id, birthday_date=timestamp_birth_datetime)

    bot.edit_message_text("Данные записаны!", message_id=call.message.message_id,
                          chat_id=call.message.chat.id, reply_markup=None)
    bot.send_message(call.message.chat.id, 'Теперь можешь нажимать на кнопку',
                     reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))
