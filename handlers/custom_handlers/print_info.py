from loader import bot
from telebot.types import Message, CallbackQuery
from keyboards.inline.default_inline import default_kb_inline
from datetime import datetime, timedelta
from database.botinfo_interaction import get_next_phrase, get_subscriber_info, add_request_to_tab
import pytz

# def order_day(dismissal_day):
#     spring = datetime.strptime(demobilization_spring, '%d-%m')
#     autumn = datetime.strptime(demobilization_autumn, '%d-%m')
#     my_date = datetime.strptime(dismissal_day, '%Y-%m-%d').replace(year=1900)
#     if spring <= my_date <= autumn:
#         new_date = spring.replace(year=datetime.strptime(dismissal_day, '%Y-%m-%d').year)
#         return new_date
#     else:
#         if 9 <= my_date.month <= 12:
#             new_date = autumn.replace(year=datetime.strptime(dismissal_day, '%Y-%m-%d').year)
#             return new_date
#         else:
#             new_date = autumn.replace(year=datetime.strptime(dismissal_day, '%Y-%m-%d').year - 1)
#             return new_date




# def get_status(note_id, order_day, today):
#     userdict = get_soldier_info(note_id)
#     start_date = datetime.strptime(userdict.get('date_dismisal'), '%Y-%m-%d') - timedelta(days=userdict.get('period_type'))
#
#     if order_day <= 0:
#         soldier_status = 'дембель'
#     elif order_day > 0 and start_date + timedelta(days=500) < today:
#         soldier_status = 'дед'
#     elif order_day > 0 and start_date + timedelta(days=365) < today <= start_date + timedelta(days=500):
#         soldier_status = "'черпак', 'годик'"
#     elif order_day > 0 and start_date + timedelta(days=91) < today <= start_date + timedelta(days=365):
#         soldier_status = "'слон'"
#     elif start_date + timedelta(days=31) < today <= start_date + timedelta(days=91):
#         soldier_status = "'Дух', 'Салага'"
#     elif today <= start_date + timedelta(days=31):
#         soldier_status = "'Дух бесплотный', 'Запах'"
#     else:
#         soldier_status = 'ошибка работы бота'
#     return soldier_status



# @bot.message_handler(commands=["subscribers"], func=lambda message: message.from_user.id == int(admin_id))
@bot.message_handler(commands=["back_button"])
def make_button(message: Message):
    bot.send_message(message.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                                 reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print result']))




@bot.callback_query_handler(func=lambda query: query.data == 'print result')
def print_user_info(call: CallbackQuery):
    subscriber = get_subscriber_info(call.from_user.id)
    peremennaya = 888
    peremennaya_2 = "Подросток"
    # print(subscriber)
    if subscriber:
        # print(soldier)
        if subscriber['birthday_date'] and subscriber['birth_time']:
            add_request_to_tab(subscriber['subscriber_id'])
            timestamp = call.message.date
            # Установите желаемый часовой пояс
            desired_timezone = pytz.timezone('Europe/Moscow')  # Пример: Часовой пояс Москвы


            # =================== считаю возраст
            # Разделите день и время
            date_parts = subscriber['birthday_date'].split('-')
            time_parts = subscriber['birth_time'].split(':')
            # Преобразуйте строки в числа
            year = int(date_parts[0])
            month = int(date_parts[1])
            day = int(date_parts[2])
            hour = int(time_parts[0])
            minute = int(time_parts[1])

            # Создайте объект datetime
            dob = datetime(year, month, day, hour, minute)
            # ========================отформатировал др  теперь считаю

            # Преобразуйте timestamp в объект datetime с учетом часового пояса
            current_datetime = datetime.fromtimestamp(timestamp, tz=desired_timezone)

            # Преобразуйте дату рождения в тот же часовой пояс
            dob = dob.replace(tzinfo=desired_timezone)

            # Рассчитайте возраст
            age = current_datetime - dob

            # Округлите возраст до минут
            age_minutes = age.total_seconds() // 60
            age_hours = age_minutes / 60
            age_days = age_hours / 24

            # ========= получаю годы
            # Получите текущую дату

            # Вычислите разницу в годах
            age_year = current_datetime.year - dob.year

            # Уменьшите год, если день рождения еще не наступил в этом году
            if (current_datetime.month, current_datetime.day) < (dob.month, dob.day):
                age_year -= 1




            phrase = get_next_phrase(subscriber['subscriber_id'])
            # ========= получаю статус
            # my_status = get_status(subscriber.get('note_id'), day_before_order, today)

            bot.edit_message_text(f"Сейчас: {current_datetime}\n"
                                  f"- Тебе {age_year} лет\n"
                                  f"- Ты уже прожил:\n"
                                  f"---{round(age_days, 1)} дней\n"
                                  f"---{round(age_hours, 1)} часов\n"
                                  f"---{int(round(age_minutes, 0))} минут\n"
                                  f"- Твоя возрастная категория: '{peremennaya_2}'\n"
                                  , message_id=call.message.message_id, chat_id=call.message.chat.id,
                                  reply_markup=None)
            bot.send_message(call.from_user.id, f'========================\n'
                                                f'{phrase}\n'
                                                f'========================')

            bot.send_message(call.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                             reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print result']))
        else:
            bot.send_message(call.from_user.id, 'анкета не заполнена некорректно перезапустите бота')
    else: #нужно ли это условие?
        bot.send_message(call.from_user.id, 'Вы не запустили бота')
