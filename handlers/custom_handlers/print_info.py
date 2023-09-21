from loader import bot
from telebot.types import Message, CallbackQuery
from keyboards.inline.default_inline import default_kb_inline
from datetime import datetime
from database.botinfo_interaction import get_dismissal
from config_data.config import demobilization_autumn, demobilization_spring


def order_day(dismissal_day):
    spring = datetime.strptime(demobilization_spring, '%d-%m')
    autumn = datetime.strptime(demobilization_autumn, '%d-%m')
    my_date = datetime.strptime(dismissal_day, '%Y-%m-%d').replace(year=1900)
    if spring <= my_date <= autumn:
        new_date = spring.replace(year=datetime.strptime(dismissal_day, '%Y-%m-%d').year)
        return new_date
    else:
        if 9 <= my_date.month <= 12:
            new_date = autumn.replace(year=datetime.strptime(dismissal_day, '%Y-%m-%d').year)
            return new_date
        else:
            new_date = autumn.replace(year=datetime.strptime(dismissal_day, '%Y-%m-%d').year - 1)
            return new_date


@bot.callback_query_handler(func=lambda query: query.data == 'print result')
def print_user_info(call: CallbackQuery):

    timestamp = call.message.date
    # Преобразование timestamp в объект datetime
    dt_object = datetime.utcfromtimestamp(timestamp)
    formatted_date = dt_object.strftime('%d-%m-%Y')
    # =================== считаю дни до увольнения
    finish_date_no_format = get_dismissal(call.from_user.id)
    date2 = datetime.strptime(finish_date_no_format, '%Y-%m-%d')
    today = datetime.strptime(dt_object.strftime('%Y-%m-%d'+' 00:00:00'), '%Y-%m-%d %H:%M:%S')
    remaining_days = (date2 - today).days
    # =================== считаю дни до приказа
    my_order_day = order_day(finish_date_no_format)
    day_before_order = (my_order_day - today).days

    bot.edit_message_text(f"Сегодня: {formatted_date}\n"
                          "Пздравляю!\n"
                          f"До конца службы осталось: {remaining_days} дней\n"
                          f"До приказа о увольнении ({my_order_day.date()}) осталось: {day_before_order} дней\n"
                          # "Текущий статус: 3\n"
                          , message_id=call.message.message_id, chat_id=call.message.chat.id,
                          reply_markup=None)
    # bot.send_message(call.from_user.id, 'Вместо этого сообщения скоро будут интересные факты')

    bot.send_message(call.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                     reply_markup=default_kb_inline(['Сколько дедушке осталось?'], ['print result']))

