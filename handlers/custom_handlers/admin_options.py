from loader import bot
from telebot.types import Message
from database.botinfo_interaction import count_active_user, get_userid_list
from config_data.config import admin_id
from states.admin_state import Admin

@bot.message_handler(commands=["admin"], func=lambda message: message.from_user.id == int(admin_id))
def print_admin_commands(message: Message):
    bot.reply_to(message, f"Команды для администрирования:\n"
                          f"/subscribers - посмотреть число подписчиков\n"
                          f"/send_for_all - разослать текст всем пользователям")

@bot.message_handler(commands=["subscribers"], func=lambda message: message.from_user.id == int(admin_id))
def counter_subscribers(message: Message):
    bot.reply_to(message, f"Число активных подписчиков = {count_active_user()}")


@bot.message_handler(commands=["send_for_all"], func=lambda message: message.from_user.id == int(admin_id))
def get_advert_text(message: Message):
    bot.set_state(message.from_user.id, Admin.advertising, message.chat.id)
    bot.send_message(message.from_user.id, "Какой текст вы хотите разослать?")


@bot.message_handler(state=Admin.advertising, func=lambda message: message.from_user.id == int(admin_id))
def send_message(message: Message):
    bot.set_state(message.from_user.id, Admin.after, message.chat.id)
    for uid in get_userid_list():
        bot.send_message(uid, f'{message.text}')

