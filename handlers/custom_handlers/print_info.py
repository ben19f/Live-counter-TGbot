from loader import bot
# from telegram import ParseMode
from telebot.types import Message, CallbackQuery
from keyboards.inline.default_inline import default_kb_inline
from datetime import datetime, timedelta
from database.botinfo_interaction import get_next_phrase, get_subscriber_info, add_request_to_tab
from config_data.config import PHOTO_LOCATION
import pytz


@bot.message_handler(commands=["back_button"])
def make_button(message: Message):
    bot.send_message(message.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                     reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))


def get_age(current_datetime: datetime, timestamp_birthday: int, desired_timezone) -> tuple[int, int, int, int]:
    """
    Считаем точный возраст.
    : current_datetime: текущее время в формате '2023-11-14 10:41:50.626426+05:00'
    : timestamp_birthday: timestamp
    : desired_timezone: pytz.timezone('Asia/Magadan')
    """
    print(f'Функция get_age получила {current_datetime}')


    # Преобразование timestamp в объект datetime
    dt_object_utc = datetime.utcfromtimestamp(float(timestamp_birthday)).replace(tzinfo=pytz.utc)
    birthday = dt_object_utc.astimezone(desired_timezone)
    print(f'Дата рождения в формате {birthday}')
    # Рассчитайте возраст

    age_year = current_datetime.year - birthday.year
    # Уменьшите год, если день рождения еще не наступил в этом году
    if (current_datetime.month, current_datetime.day) < (birthday.month, birthday.day):
        age_year -= 1

    # ====================================================
    age_timedelta = current_datetime - birthday
    # Округлите возраст до минут
    age_minutes = age_timedelta.total_seconds() // 60
    print(f'age_minutes {age_minutes}')
    age_hours = age_minutes // 60
    print(f'age_hours {age_hours}')
    age_days = age_hours // 24
    print(f'age_days {age_days}')


    return int(age_year), int(age_days), int(age_hours), int(age_minutes)


def next_bd(current_datetime: datetime, timestamp_birthday: int, desired_timezone):
    print('функция next_bd')
    # Преобразование timestamp в объект datetime
    dt_object_utc = datetime.utcfromtimestamp(float(timestamp_birthday)).replace(tzinfo=pytz.utc)
    birthday = dt_object_utc.astimezone(desired_timezone)



    # Преобразуйте строки в числа
    year = int(current_datetime.year)
    month = int(birthday.month)
    day = int(birthday.day)
    hour = int(birthday.hour)
    minute = int(birthday.minute)
    # Создайте объект datetime
    dob = datetime(year, month, day, hour, minute)

    # Находим ближайший будущий день рождения
    birthday_current_year = datetime(current_datetime.year, dob.month, dob.day, dob.hour, dob.minute)
    current_datetime_format = datetime(current_datetime.year, current_datetime.month, current_datetime.day,
                                       current_datetime.hour, current_datetime.minute)
    if birthday_current_year < current_datetime_format:
        next_birthday = desired_timezone.localize(
            datetime(current_datetime_format.year + 1, dob.month, dob.day, dob.hour, dob.minute))
    else:
        next_birthday = desired_timezone.localize(
            datetime(current_datetime_format.year, dob.month, dob.day, dob.hour, dob.minute))
    # Рассчитываем разницу

    time_until_birthday = next_birthday - current_datetime

    # Извлекаем дни, часы и минуты
    days_until_birthday = time_until_birthday.days
    hours_until_birthday = time_until_birthday.seconds // 3600
    minutes_until_birthday = (time_until_birthday.seconds % 3600) // 60

    return days_until_birthday, hours_until_birthday, minutes_until_birthday


def day_od(current_datetime, subscriber_dict):
    # ================ привожу дату рождения из словаря к нужному виду=============================
    # Разделите день и время
    date_parts = subscriber_dict['birthday_date'].split('-')
    time_parts = subscriber_dict['birth_time'].split(':')
    # Преобразуйте строки в числа
    year = int(date_parts[0])
    month = int(date_parts[1])
    day = int(date_parts[2])
    hour = int(time_parts[0])
    minute = int(time_parts[1])
    # Создайте объект datetime
    dob = datetime(year, month, day, hour, minute)

    sss_age = 73
    # Расчет даты пенсионного возраста

    retirement_date = dob + timedelta(days=(sss_age * 365))  # Учитываем средний год как 365 дней
    # Установка времени на 00:00:01
    retirement_date = retirement_date.replace(hour=0, minute=0, second=1)
    retirement_date = pytz.timezone(subscriber_dict['timezone']).localize(
        datetime(retirement_date.year, retirement_date.month, retirement_date.day,
                 retirement_date.hour, retirement_date.minute))
    # Рассчитываем разницу
    time_until_retirement = retirement_date - current_datetime
    # Извлекаем дни, часы и минуты из разницы
    days_until_retirement = time_until_retirement.days
    hours_until_retirement = time_until_retirement.seconds // 3600
    minutes_until_retirement = (time_until_retirement.seconds % 3600) // 60
    return days_until_retirement, hours_until_retirement, minutes_until_retirement


@bot.callback_query_handler(func=lambda query: query.data == 'print_result')
def print_user_info(call: CallbackQuery):
    current_datetime = datetime.now()
    emoji_smiley_devil = '😈'
    subscriber = get_subscriber_info(call.from_user.id)
    if subscriber:
        desired_timezone = pytz.timezone(subscriber['timezone'])
        current_datetime_with_timezone = desired_timezone.localize(current_datetime)
        # Форматируем смещение часового пояса в требуемый формат
        offset = current_datetime_with_timezone.strftime('%z')

        offset_formatted = f"{offset[:3]}:{offset[3:]}"
        print(f'offset_formatted {offset_formatted}')
        formatted_datetime = current_datetime_with_timezone.strftime('%Y-%m-%d %H:%M:%S (UTC %z)').replace(offset,
                                                                                                           offset_formatted)
        print(f'formatted_datetime {formatted_datetime}')
        print(f'передаю в функцию {current_datetime_with_timezone}')
        if subscriber['birthday_date']:
            add_request_to_tab(subscriber['tg_id'])
            # получаю текущие данные
            age_year, age_days, age_hours, age_minutes = get_age(current_datetime_with_timezone,
                                                                 subscriber['birthday_date'], desired_timezone)
            # получаю фразу
            phrase = get_next_phrase(subscriber['tg_id'])
            # ===================== ближайший др

            dub, hub, mub = next_bd(current_datetime_with_timezone,
                                                                 subscriber['birthday_date'], desired_timezone)

            # до смерти осталось
            dead_day, dead_hour, dead_min = day_od(current_datetime, subscriber)
            # ========= получаю статус (пожилой подросток и тд....)
            bot.edit_message_text(f"Сейчас: {formatted_datetime}\n"

                                  f"Ты уже прожил:\n"
                                  f"--- {round(age_days, 1)} дней\n"
                                  f"--- {round(age_hours, 1)} часов\n"
                                  f"--- {int(round(age_minutes, 0))} минут\n\n"
                                  f"Тебе {age_year} года/лет\n\n"
                                  f"До ближайшего дня рождения осталось:\n"
                                  f"{dub} дней, {hub} часов, {mub} минут\n\n"
                                  f"Ожидаемая продолжительность жизни в России 73 года\n"
                                  f"(источник: http://kremlin.ru/events/president/news/72084\)\n\n"
                                  f"Тебе осталось: {dead_day} дней, {dead_hour} часов, {dead_min} минут {emoji_smiley_devil} (до 73х лет)"

                                  # f"- Твоя возрастная категория: '{peremennaya_2}'\n"
                                  , message_id=call.message.message_id, chat_id=call.message.chat.id,
                                  reply_markup=None)
            with open(f'{PHOTO_LOCATION}/reklama.jpg', 'rb') as photo:
                bot.send_photo(call.from_user.id, photo, caption=f'========================\n'
                                                                 f'{phrase}\n'
                                                                 f'========================')
            bot.send_message(call.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                             reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print result']))
        else:
            bot.send_message(call.from_user.id, 'анкета заполнена некорректно перезапустите бота')
    else:
        bot.send_message(call.from_user.id, 'Вы не запустили бота')
