import telebot
from loader import bot
from telebot.types import Message
from database.botinfo_interaction import count_active_user, get_userid_list, update_unsubscribe_date
from config_data.config import admin_id, LOGFILES_LOCATION
from states.admin_state import Admin
from datetime import datetime
from keyboards.inline.default_inline import default_kb_inline
from database.botinfo_interaction import get_cell_value
from handlers.custom_handlers.print_info import manual_print_user_info
import os
import time

@bot.message_handler(commands=["admin"], func=lambda message: message.from_user.id == int(admin_id))
def print_admin_commands(message: Message):
    bot.reply_to(message, f"Команды для администрирования:\n"
                          f"/subscribers - посмотреть число подписчиков\n"
                          f"/send_advert - разослать рекламу\n"
                          f"/send_private - написать одному пользователю\n"
                          f"/send_for_all - разослать всем пользователям их инфу")


@bot.message_handler(commands=["subscribers"], func=lambda message: message.from_user.id == int(admin_id))
def counter_subscribers(message: Message):
    bot.reply_to(message, f"Число активных подписчиков = {count_active_user()}")




# ==================== отправка одному

@bot.message_handler(commands=["send_private"], func=lambda message: message.from_user.id == int(admin_id))
def ask_id(message: Message):
    bot.set_state(message.from_user.id, Admin.individual_id, message.chat.id)
    bot.send_message(message.from_user.id, "Введите id или username кому хотите написать")

@bot.message_handler(state=Admin.individual_id, func=lambda message: message.from_user.id == int(admin_id))
def get_message_text(message: Message):
    user_dict = get_cell_value(int(message.text), 'first_name', 'last_name', 'username', 'tg_id')
    bot.set_state(message.from_user.id, Admin.individual_text, message.chat.id)
    bot.send_message(message.from_user.id, f"Какой текст вы хотите отправить юзеру?:\n"
                                           f"имя: {user_dict['first_name']}\n"
                                           f"фамилия: {user_dict['last_name']}\n"
                                           f"имя юзера: {user_dict['username']}\n"
                                           f"id: {user_dict['tg_id']}")
    with bot.retrieve_data(message.from_user.id) as data:
        data['individual_id'] = user_dict['tg_id']

@bot.message_handler(state=Admin.individual_text, func=lambda message: message.from_user.id == int(admin_id))
def send_private_message(message: Message):
    bot.set_state(message.from_user.id, Admin.after, message.chat.id)
    try:
        with bot.retrieve_data(message.from_user.id) as data:
            bot.send_message(int(data['individual_id']), f'{message.text}')
            bot.send_message(int(data['individual_id']), 'Для продолжения нажми на кнопку или выбери что-то из меню',
                             reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))
    except telebot.apihelper.ApiException as e:
        bot.send_message(int(admin_id), 'Отправка не удалась читай логи')
        update_unsubscribe_date(message.from_user.id, int(datetime.now().timestamp()), str(e))




# =================================== отправка отчета по требованию админа юзеру
@bot.message_handler(commands=["send_for_all"], func=lambda message: message.from_user.id == int(admin_id))
def send_for_all_info(message: Message):
    bot.reply_to(message, f"Число подписчиков до отправки = {count_active_user()}")
    logsize = os.path.getsize(f'{LOGFILES_LOCATION}/error_logs.txt')
    for uid in get_userid_list():
        time.sleep(0.3)
        if uid != int(admin_id):
            # try:
                # Попытка отправить сообщение
            # print('# Попытка отправить сообщение')
            manual_print_user_info(uid)
            # print(f'test for {uid}')
            # except telebot.apihelper.ApiException as e:
            #     update_unsubscribe_date(uid, int(datetime.now().timestamp()), str(e))
    new_logsize = os.path.getsize(f'{LOGFILES_LOCATION}/error_logs.txt')
    if not logsize == new_logsize:
        bot.send_message(message.from_user.id, 'были ошибки при отправке')

    bot.reply_to(message, f"Число активных подписчиков после отправки = {count_active_user()}")
