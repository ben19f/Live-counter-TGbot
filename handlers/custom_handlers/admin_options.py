import telebot

from loader import bot
from telebot.types import Message
from database.botinfo_interaction import count_active_user, get_userid_list, update_unsubscribe_date
from config_data.config import admin_id
from states.admin_state import Admin
from datetime import datetime
from keyboards.inline.default_inline import default_kb_inline
from database.botinfo_interaction import get_cell_value

@bot.message_handler(commands=["admin"], func=lambda message: message.from_user.id == int(admin_id))
def print_admin_commands(message: Message):
    bot.reply_to(message, f"Команды для администрирования:\n"
                          f"/subscribers - посмотреть число подписчиков\n"
                          f"/send_to - написать одному пользователю\n"
                          f"/send_for_all - разослать текст всем пользователям")

@bot.message_handler(commands=["subscribers"], func=lambda message: message.from_user.id == int(admin_id))
def counter_subscribers(message: Message):
    bot.reply_to(message, f"Число активных подписчиков = {count_active_user()}")


@bot.message_handler(commands=["send_for_all"], func=lambda message: message.from_user.id == int(admin_id))
def get_advert_text(message: Message):
    bot.set_state(message.from_user.id, Admin.advertising, message.chat.id)
    bot.send_message(message.from_user.id, "Какой текст вы хотите разослать?")

@bot.message_handler(commands=["send_to"], func=lambda message: message.from_user.id == int(admin_id))
def ask_id(message: Message):
    bot.set_state(message.from_user.id, Admin.individual_id, message.chat.id)
    bot.send_message(message.from_user.id, "Введите id кому хотите написать")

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
    with bot.retrieve_data(message.from_user.id) as data:
        bot.send_message(int(data['individual_id']), f'{message.text}')
        bot.send_message(int(data['individual_id']), 'Для продолжения нажми на кнопку или выбери что-то из меню',
                         reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))



@bot.message_handler(state=Admin.advertising, func=lambda message: message.from_user.id == int(admin_id))
def send_message(message: Message):
    bot.set_state(message.from_user.id, Admin.after, message.chat.id)
    for uid in get_userid_list():
        try:
            # Попытка отправить сообщение
            bot.send_message(uid, f'{message.text}')
            bot.send_message(uid, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                             reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))

        except telebot.apihelper.ApiException as e:
            update_unsubscribe_date(uid, int(datetime.now().timestamp()), str(e))
