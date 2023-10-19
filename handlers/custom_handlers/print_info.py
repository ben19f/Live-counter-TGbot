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
                                 reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print result']))



def get_age(current_datetime, subscriber_dict):
    """
    возраст с учетом таймзоны
    """
    print(f'функция получила текущее время  {current_datetime}')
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
    print(f'день рождения из бд {dob}')

    print(f'выбранная таймзона формат1  {subscriber_dict["timezone"]}')
    print(f'выбранная таймзона формат2 {pytz.timezone(subscriber_dict["timezone"])}')

    # Дата рождения с учетом часового пояса
    dob = pytz.timezone(subscriber_dict['timezone']).localize(datetime(year, month, day, hour, minute))
    print(f'день рождения с учетом таймзоны {dob}')

    # Рассчитайте возраст
    age = current_datetime - dob
    print(f'расчитали возраст точный  {age}')
    # ====================================================
    # Округлите возраст до минут
    age_minutes = age.total_seconds() // 60
    age_hours = age_minutes / 60
    age_days = age_hours / 24
    # ======================================================
    # =======================возраст лет=============================
    # Вычислите разницу в годах
    age_year = current_datetime.year - dob.year

    # Уменьшите год, если день рождения еще не наступил в этом году
    if (current_datetime.month, current_datetime.day) < (dob.month, dob.day):
        age_year -= 1
    # ======================================================
    return age_year, age_days, age_hours, age_minutes
    # ====================================================
    # ======================================================

def next_bd(current_datetime, subscriber_dict):

    print('начинаю считать следующий др')
    print(f'функция "next bd" получила текущее время  {current_datetime}')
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

    # Находим ближайший будущий день рождения

    # print(current_datetime)
    birthday_current_year = datetime(current_datetime.year, dob.month, dob.day, dob.hour, dob.minute)
    current_datetime_format = datetime(current_datetime.year, current_datetime.month, current_datetime.day, current_datetime.hour, current_datetime.minute)
    # birthday_current_year = pytz.timezone(subscriber_dict['timezone']).localize(datetime(current_datetime.year, dob.month, dob.day, dob.hour, dob.minute))
    print(f'день рождения в текущем году  {birthday_current_year}')
    if birthday_current_year < current_datetime_format:
        # next_birthday = datetime(current_datetime.year + 1, dob.month, dob.day, dob.hour, dob.minute)
        next_birthday = pytz.timezone(subscriber_dict['timezone']).localize(
            datetime(current_datetime_format.year + 1, dob.month, dob.day, dob.hour, dob.minute))
    else:
        # next_birthday = datetime(current_datetime.year, dob.month, dob.day, dob.hour, dob.minute)
        next_birthday = pytz.timezone(subscriber_dict['timezone']).localize(
            datetime(current_datetime_format.year, dob.month, dob.day, dob.hour, dob.minute))
    # next_birthday = pytz.timezone(subscriber_dict['timezone']).localize(datetime(year, month, day, hour, minute))
    print(f'Ближайший ДР  {next_birthday}')
    # Рассчитываем разницу
    # current_datetime = datetime.fromtimestamp(current_datetime, tz=pytz.timezone(subscriber_dict['timezone']))
    # print(current_datetime)
    # print(type(current_datetime))
    # print(next_birthday)
    # print(type(next_birthday))
    time_until_birthday = next_birthday - current_datetime

    # Извлекаем дни, часы и минуты
    days_until_birthday = time_until_birthday.days
    hours_until_birthday = time_until_birthday.seconds // 3600
    minutes_until_birthday = (time_until_birthday.seconds % 3600) // 60

    # print(f"До ближайшего дня рождения осталось:")
    # print(f"Дней: {days_until_birthday}")
    # print(f"Часов: {hours_until_birthday}")
    # print(f"Минут: {minutes_until_birthday}")
    return days_until_birthday, hours_until_birthday, minutes_until_birthday


def day_od(current_datetime, subscriber_dict):
    # ================ привожу дату рождения из словаря к нужному виду=============================
    # Разделите день и время
    print('считаю дату смерти')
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
    # Дата рождения с учетом часового пояса

    # ====================================================


    sss_age = 73
    # Получение текущей даты и времени
    # current_datetime = datetime.fromtimestamp(current_timestamp)
    # current_datetime = current_datetime.replace(tzinfo=pytz.timezone(subscriber_dict['timezone']))
    # print(current_datetime)
    # Расчет даты пенсионного возраста

    retirement_date = dob + timedelta(days=(sss_age * 365))  # Учитываем средний год как 365 дней
    # Установка времени на 00:00:01
    retirement_date = retirement_date.replace(hour=0, minute=0, second=1)
    retirement_date = pytz.timezone(subscriber_dict['timezone']).localize(datetime(retirement_date.year, retirement_date.month, retirement_date.day,
                                       retirement_date.hour, retirement_date.minute))
    # print(retirement_date)
    # Рассчитываем разницу
    print(f'текущее время перед дод  {current_datetime}')
    # current_datetime_format = datetime(current_datetime.year, current_datetime.month, current_datetime.day,
    #                                    current_datetime.hour, current_datetime.minute)
    print(f'максимальный возраст в дате  {retirement_date}')
    time_until_retirement = retirement_date - current_datetime
    print(time_until_retirement)
    # print(time_until_retirement)
    # Извлекаем дни, часы и минуты из разницы
    days_until_retirement = time_until_retirement.days
    print(days_until_retirement)
    hours_until_retirement = time_until_retirement.seconds // 3600
    print(hours_until_retirement)
    minutes_until_retirement = (time_until_retirement.seconds % 3600) // 60
    print(minutes_until_retirement)
    return days_until_retirement, hours_until_retirement, minutes_until_retirement


@bot.callback_query_handler(func=lambda query: query.data == 'print result')
def print_user_info(call: CallbackQuery):
    print('======================================Начало запроса============================')
    emoji_smiley_devil = '😈'
    subscriber = get_subscriber_info(call.from_user.id)
    desired_timezone = pytz.timezone(subscriber['timezone'])
    print(f'таймзона выбранная юзером {desired_timezone}')
    current_datetime = datetime.now(desired_timezone)


    # ============================ зачем эти
    print(f'текущее время с учетом таймзоны {current_datetime}')
    # Форматируем смещение часового пояса в требуемый формат
    offset = current_datetime.strftime('%z')
    offset_formatted = f"{offset[:3]}:{offset[3:]}"
    formatted_datetime = current_datetime.strftime('%Y-%m-%d %H:%M:%S (UTC %z)').replace(offset, offset_formatted)

    # ===========================

    if subscriber:
        if subscriber['birthday_date'] and subscriber['birth_time']:
            add_request_to_tab(subscriber['subscriber_id'])
            # получаю текущие данные
            age_year, age_days, age_hours, age_minutes = get_age(current_datetime, subscriber)
            # получаю фразу
            phrase = get_next_phrase(subscriber['subscriber_id'])
            # ===================== ближайший др
            dub, hub, mub = next_bd(current_datetime, subscriber)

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
                                  f"Тебе осталось (до 73х лет): {dead_day} дней, {dead_hour} часов, {dead_min} минут {emoji_smiley_devil}"



                                  # f"- Твоя возрастная категория: '{peremennaya_2}'\n"
                                  , message_id=call.message.message_id, chat_id=call.message.chat.id,
                                  reply_markup=None)
            with open(f'{PHOTO_LOCATION}/reklama.jpg', 'rb') as photo:
                bot.send_photo(call.from_user.id, photo, caption=f'========================\n'
                                                f'{phrase}\n'
                                                f'========================')
            # bot.send_message(call.from_user.id, f'========================\n'
            #                                     f'{phrase}\n'
            #                                     f'========================')

            bot.send_message(call.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                             reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print result']))
        else:
            bot.send_message(call.from_user.id, 'анкета заполнена некорректно перезапустите бота')
    else: #нужно ли это условие?
        bot.send_message(call.from_user.id, 'Вы не запустили бота')
