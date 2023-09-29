from loader import bot
from telebot.types import Message, CallbackQuery
from states.user_state import Subscriber
from config_data.config import report_admin_id
from database.botinfo_interaction import add_report_to_tab, get_subscriber_info, get_soldier_info
from datetime import datetime


@bot.message_handler(commands=["report_problem"])
def add_report_tab(message: Message):
    subscriber = get_subscriber_info(message.from_user.id)
    if subscriber:
        bot.set_state(message.from_user.id, Subscriber)
        soldier = get_soldier_info(subscriber.get('note_id'))
        with bot.retrieve_data(message.from_user.id) as data:
            data['soldier_id'] = subscriber.get('note_id')
            last_report = soldier.get('counter_reports')
        if last_report != str(datetime.now().date()):
            bot.set_state(message.from_user.id, Subscriber.report_problem, message.chat.id)
            bot.send_message(message.from_user.id, "Напишите что вы хотите сообщить администрации\n"
                                               "- в администрацию можно писать только раз в сутки\n"
                                               "- максимальная длина сообщения 400 символов\n"
                                               "- сообщение может содержать только текст")
        else:
            bot.send_message(message.from_user.id, 'в администрацию можно писать только раз в сутки\n'
                                                   'следующий отчет только завтра')
    else:
        bot.send_message(message.from_user.id, 'Вы не запустили бота')


@bot.message_handler(state=Subscriber.report_problem)
def send_message_to_admin(message: Message):
    lentext =len(message.text)
    if lentext > 400:
        bot.send_message(message.from_user.id,  f"Длина сообщения {lentext} символов\n"
                                                f"сделайте его короче и попробуйте снова")
    else:
        with bot.retrieve_data(message.from_user.id) as data:
            add_report_to_tab(data['soldier_id'], datetime.now().date())
        bot.set_state(message.from_user.id, Subscriber.user_id, message.chat.id)
        bot.send_message(report_admin_id, f'{message.from_user.id} написал:\n'
                                          f'{message.text}')
        bot.send_message(message.from_user.id, 'Спасибо ваше сообщение принято')

