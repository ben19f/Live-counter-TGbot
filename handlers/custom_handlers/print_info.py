from loader import bot
from telebot.types import Message, CallbackQuery
from keyboards.inline.default_inline import default_kb_inline
from datetime import datetime, timedelta
from database.botinfo_interaction import get_next_phrase, get_soldier_info, get_subscriber_info, add_request_to_tab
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




def get_status(note_id, order_day, today):
    userdict = get_soldier_info(note_id)
    start_date = datetime.strptime(userdict.get('date_dismisal'), '%Y-%m-%d') - timedelta(days=userdict.get('period_type'))

    if order_day <= 0:
        soldier_status = 'дембель'
    elif order_day > 0 and start_date + timedelta(days=500) < today:
        soldier_status = 'дед'
    elif order_day > 0 and start_date + timedelta(days=365) < today <= start_date + timedelta(days=500):
        soldier_status = "'черпак', 'годик'"
    elif order_day > 0 and start_date + timedelta(days=91) < today <= start_date + timedelta(days=365):
        soldier_status = "'слон'"
    elif start_date + timedelta(days=31) < today <= start_date + timedelta(days=91):
        soldier_status = "'Дух', 'Салага'"
    elif today <= start_date + timedelta(days=31):
        soldier_status = "'Дух бесплотный', 'Запах'"
    else:
        soldier_status = 'ошибка работы бота'
    return soldier_status



# @bot.message_handler(commands=["subscribers"], func=lambda message: message.from_user.id == int(admin_id))
@bot.message_handler(commands=["sdo"])
def make_button(message: Message):
    bot.send_message(message.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                                 reply_markup=default_kb_inline(['Сколько дедушке осталось?'], ['print result']))




@bot.callback_query_handler(func=lambda query: query.data == 'print result')
def print_user_info(call: CallbackQuery):
    subscriber = get_subscriber_info(call.from_user.id)
    # print(subscriber)
    if subscriber:
        soldier = get_soldier_info(subscriber.get('note_id'))
        # print(soldier)
        # print()
        if soldier.get('date_dismisal') and soldier.get('period_type') and soldier.get('period_type') != 0:
            add_request_to_tab(subscriber.get('note_id'))
            timestamp = call.message.date
            # Преобразование timestamp в объект datetime
            dt_object = datetime.utcfromtimestamp(timestamp)
            # =================== заношу даты в переменные
            finish_date = datetime.strptime(soldier.get('date_dismisal'), '%Y-%m-%d')
            today = datetime.strptime(dt_object.strftime('%Y-%m-%d'+' 00:00:00'), '%Y-%m-%d %H:%M:%S')
            today_formatted_date = dt_object.strftime('%d-%m-%Y')
            # =================== считаю дни до приказа
            my_order_day = order_day(soldier.get('date_dismisal'))
            day_before_order = (my_order_day - today).days
            # ========= получаю цитату
            phrase = get_next_phrase(subscriber.get('note_id'))
            # ========= получаю статус
            my_status = get_status(subscriber.get('note_id'), day_before_order, today)

            bot.edit_message_text(f"Сегодня: {today_formatted_date}\n"
                                  "Пздравляю!\n"
                                  f"До конца службы осталось: {(finish_date - today).days} дней\n"
                                  f"До приказа о увольнении ({my_order_day.date()}) осталось: {day_before_order} дней\n"
                                  f"Текущий статус:      '{my_status}'\n"
                                  , message_id=call.message.message_id, chat_id=call.message.chat.id,
                                  reply_markup=None)
            bot.send_message(call.from_user.id, f'========================\n'
                                                f'{phrase}\n'
                                                f'========================')

            bot.send_message(call.from_user.id, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                             reply_markup=default_kb_inline(['Сколько дедушке осталось?'], ['print result']))
        else:
            bot.send_message(call.from_user.id, 'анкета не заполнена некорректно перезапустите бота')
    else: #нужно ли это условие?
        bot.send_message(call.from_user.id, 'Вы не запустили бота')
