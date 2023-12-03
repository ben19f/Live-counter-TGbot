import telebot.apihelper
from loader import bot
from telebot.types import Message, CallbackQuery
from keyboards.inline.default_inline import default_kb_inline
from datetime import datetime, timedelta
from database.botinfo_interaction import get_next_phrase_image, get_subscriber_info, add_request_to_tab, update_unsubscribe_date
from config_data.config import PHOTO_LOCATION, MAX_AGE, SOURCE_MAX_AGE, admin_id, LOGFILES_LOCATION
import pytz
# import os

def birthday_of_seconds(timestamp: int, desired_timezone):
    """Переводит таймштамп в дату рождения в указаном часовом поясе"""
    dt_object_utc = datetime.utcfromtimestamp(float(timestamp)).replace(tzinfo=pytz.utc)
    birthday = dt_object_utc.astimezone(desired_timezone)
    return birthday


@bot.message_handler(commands=["back_button"])
def make_button(message: Message):
    bot.send_message(message.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                     reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))


def get_age(current_datetime: datetime, timestamp_birthday: int, desired_timezone):
    """
    Считаем точный возраст.
    :current_datetime datetime: текущее время в формате '2023-11-14 10:41:50.626426+05:00'
    :timestamp_birthday int: timestamp
    :desired_timezone timezone: pytz.timezone('Asia/Magadan')
    :return : кортеж (age_year, age_days, age_hours, age_minutes)
    """
    birthday = birthday_of_seconds(timestamp_birthday, desired_timezone)
    age_year = current_datetime.year - birthday.year
    # Уменьшите год, если день рождения еще не наступил в этом году
    if (current_datetime.month, current_datetime.day) < (birthday.month, birthday.day):
        age_year -= 1

    age_timedelta = current_datetime - birthday
    age_minutes = int(age_timedelta.total_seconds() // 60)
    age_hours = int(age_minutes // 60)
    age_days = int(age_hours // 24)
    return age_year, age_days, age_hours, age_minutes


def next_birthday(current_datetime: datetime, timestamp_birthday: int, desired_timezone):
    """Расчет ближайшего ДР"""
    # надо добавить расчет с учетом 29 февраля
    # Преобразование timestamp в объект datetime
    birthday = birthday_of_seconds(timestamp_birthday, desired_timezone)
    # Находим ближайший будущий день рождения
    birthday_current_year = datetime(current_datetime.year, birthday.month, birthday.day, birthday.hour, birthday.minute)
    current_datetime_format = datetime(current_datetime.year, current_datetime.month, current_datetime.day,
                                       current_datetime.hour, current_datetime.minute)
    if birthday_current_year < current_datetime_format:
        next_birthday = desired_timezone.localize(
            datetime(current_datetime_format.year + 1, birthday.month, birthday.day, birthday.hour, birthday.minute))
    else:
        next_birthday = desired_timezone.localize(
            datetime(current_datetime_format.year, birthday.month, birthday.day, birthday.hour, birthday.minute))
    # Рассчитываем разницу
    time_until_birthday = next_birthday - current_datetime
    # Извлекаем дни, часы и минуты
    days_until_birthday = time_until_birthday.days
    hours_until_birthday = time_until_birthday.seconds // 3600
    minutes_until_birthday = (time_until_birthday.seconds % 3600) // 60
    return next_birthday, days_until_birthday, hours_until_birthday, minutes_until_birthday


def day_od(current_datetime: datetime, timestamp_birthday: int):
    """Считает сколько времени осталось до ожидаемого возраста"""
    # Длительность жизни секунд
    live_period = int(MAX_AGE) * 365 * 24 * 60 * 60
    dod_timestamp = timestamp_birthday + live_period
    current_timestamp = int(current_datetime.timestamp())
    time_left = dod_timestamp - current_timestamp
    # Вычисление дней, часов и минут
    days = time_left // (24 * 3600)
    remaining_seconds = time_left % (24 * 3600)
    hours = remaining_seconds // 3600
    remaining_seconds %= 3600
    minutes = remaining_seconds // 60
    return days, hours, minutes


@bot.callback_query_handler(func=lambda query: query.data == 'print_result')
def print_user_info(call: CallbackQuery):
    subscriber = get_subscriber_info(call.from_user.id)
    if subscriber:
        desired_timezone = pytz.timezone(subscriber['timezone'])
        current_datetime = datetime.now(desired_timezone)
        emoji_smiley_devil = '😈'
        # Форматируем смещение часового пояса в требуемый формат
        offset = current_datetime.strftime('%z')
        offset_formatted = f"{offset[:3]}:{offset[3:]}"
        if subscriber['birthday_date']:
            # получаю фразу и записываю запрос в счетчик
            add_request_to_tab(subscriber['tg_id'])
            phrase, image_path = get_next_phrase_image(subscriber['tg_id'])
            # phrase, image_path = get_next_phrase_image(subscriber['tg_id'])
            # absolute_path = os.path.join(os.getcwd(), image_path)
            try:
            # получаю текущие данные
                age_year, age_days, age_hours, age_minutes = get_age(current_datetime,
                                                                     subscriber['birthday_date'], desired_timezone)

                next_bd, dub, hub, mub = next_birthday(current_datetime,
                                                       subscriber['birthday_date'], desired_timezone)

                dead_day, dead_hour, dead_min = day_od(current_datetime, subscriber['birthday_date'])
                # ========= получаю статус (пожилой подросток и тд....)
                formatted_datetime = current_datetime.strftime("%d-%m-%Y %H:%M:%S (UTC %z)").replace(offset,
                                                                                                     offset_formatted)
                bot.delete_message(message_id=call.message.message_id, chat_id=call.message.chat.id)
                bot.send_message(call.from_user.id, f"Сейчас: {formatted_datetime}\n"
                                      f"Ты уже прожил:\n"
                                      f"--- {age_days} дней\n"
                                      f"--- {age_hours} часов\n"
                                      f"--- {age_minutes} минут\n\n"
                                      f"Тебе {age_year} года/лет\n\n"
                                      f"До ближайшего дня рождения ({next_bd.strftime('%d-%m-%Y')}) осталось:\n"
                                      f"{dub} дней, {hub} часов, {mub} минут\n\n"
                                      f"Ожидаемая продолжительность жизни в России {MAX_AGE} года\n"
                                      f"(источник: {SOURCE_MAX_AGE}\)\n\n"
                                      f"Тебе осталось: {dead_day} дней, {dead_hour} часов, {dead_min} минут {emoji_smiley_devil} (до {MAX_AGE}х лет)"
                                      # f"- Твоя возрастная категория: '{peremennaya_2}'\n"
                                 )

                # with open(f'../../outside/images/1.jpg', 'rb') as photo:
                with open(f'{PHOTO_LOCATION}/{image_path}', 'rb') as photo:
                    bot.send_photo(call.from_user.id, photo, caption=f'========================\n'
                                                                     f'{phrase}\n'
                                                                     f'========================')
                bot.send_message(call.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                                 reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))
            except Exception:
                bot.send_message(call.from_user.id, 'чтото не так на стороне нашего сервера\n'
                                                    'Приносим извинения за эту ошибку\n'
                                                    ' перезапустите бота через меню')
                with open(f'{LOGFILES_LOCATION}/error_logs.txt', 'a') as file:
                    file.write(f"у юзера {call.from_user.id} Были ошибки при запросе инфы. дата происшествия {current_datetime}\n")
        else:
            bot.send_message(call.from_user.id, 'анкета заполнена некорректно перезапустите бота')
    else:
        bot.send_message(call.from_user.id, 'Вы не запустили бота')



# =================================== отправка отчета по требованию админа юзеру
def manual_print_user_info(tg_uid):
    subscriber = get_subscriber_info(tg_uid)
    if subscriber:
        desired_timezone = pytz.timezone(subscriber['timezone'])
        current_datetime = datetime.now(desired_timezone)
        emoji_smiley_devil = '😈'
        # Форматируем смещение часового пояса в требуемый формат
        offset = current_datetime.strftime('%z')
        offset_formatted = f"{offset[:3]}:{offset[3:]}"
        if subscriber['birthday_date']:
            # получаю фразу и записываю запрос в счетчик
            add_request_to_tab(subscriber['tg_id'])
            phrase, image_path = get_next_phrase_image(subscriber['tg_id'])
            # получаю текущие данные
            try:
                age_year, age_days, age_hours, age_minutes = get_age(current_datetime,
                                                                     subscriber['birthday_date'], desired_timezone)

                next_bd, dub, hub, mub = next_birthday(current_datetime,
                                                       subscriber['birthday_date'], desired_timezone)

                dead_day, dead_hour, dead_min = day_od(current_datetime, subscriber['birthday_date'])
                # ========= получаю статус (пожилой подросток и тд....)
                formatted_datetime = current_datetime.strftime("%d-%m-%Y %H:%M:%S (UTC %z)").replace(offset,
                                                                                                     offset_formatted)
                try:
                    bot.send_message(tg_uid, f"Сейчас: {formatted_datetime}\n"
                                          f"Ты уже прожил:\n"
                                          f"--- {age_days} дней\n"
                                          f"--- {age_hours} часов\n"
                                          f"--- {age_minutes} минут\n\n"
                                          f"Тебе {age_year} года/лет\n\n"
                                          f"До ближайшего дня рождения ({next_bd.strftime('%d-%m-%Y')}) осталось:\n"
                                          f"{dub} дней, {hub} часов, {mub} минут\n\n"
                                          f"Ожидаемая продолжительность жизни в России {MAX_AGE} года\n"
                                          f"(источник: {SOURCE_MAX_AGE}\)\n\n"
                                          f"Тебе осталось: {dead_day} дней, {dead_hour} часов, {dead_min} минут {emoji_smiley_devil} (до {MAX_AGE}х лет)"
                                          # f"- Твоя возрастная категория: '{peremennaya_2}'\n"
                                     )
                except telebot.apihelper.ApiException as e:
                    update_unsubscribe_date(tg_uid, int(datetime.now().timestamp()), str(e))
                # with open(f'../../outside/images/1.jpg', 'rb') as photo:
                with open(f'{PHOTO_LOCATION}/{image_path}', 'rb') as photo:
                    bot.send_photo(tg_uid, photo, caption=f'========================\n'
                                                                     f'{phrase}\n'
                                                                     f'========================')

                bot.send_message(tg_uid, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                                 reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))
            except Exception:
                with open(f'{LOGFILES_LOCATION}/error_logs.txt', 'a') as file:
                    file.write(f"у юзера {tg_uid} Были ошибки при рассылке инфы всем юзерам. дата происшествия {current_datetime}\n")
        else:
            bot.send_message(tg_uid, 'Если бы вы закончили регистрацию я бы мог прислать вам свои расчеты\n'
                                     'Перезапустите бота и введите данные для этого вам надо ввести команду\n'
                                     '/start')