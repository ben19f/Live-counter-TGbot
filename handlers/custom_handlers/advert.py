import telebot
import time
from loader import bot
from telebot.types import Message, CallbackQuery
from database.botinfo_interaction import get_userid_list, update_unsubscribe_date
from config_data.config import admin_id
from states.admin_state import Admin
from datetime import datetime
from keyboards.inline.default_inline import default_kb_inline
from database.botinfo_interaction import get_cell_value


@bot.message_handler(commands=["send_advert"], func=lambda message: message.from_user.id == int(admin_id))
def get_advert_type(message: Message):
    bot.set_state(message.from_user.id, Admin.advertising, message.chat.id)
    bot.send_message(message.from_user.id, 'Какой тип рекламы рассылаем?',
                     reply_markup=default_kb_inline(['Текст', 'Картинка (+текст)', 'Галерея Н/Р', 'Галерея (+текст) Н/Р', 'тип5 Н/Р'],
                                                    ['text', 'image+text', 'galery', 'galery+text', 'type5']))


@bot.callback_query_handler(state=Admin.advertising, func=lambda query: query.data == 'text' and query.from_user.id == int(admin_id))
def get_advert_text(call: CallbackQuery):
    bot.set_state(call.from_user.id, Admin.advertising_text, call.message.chat.id)
    bot.send_message(call.from_user.id, "Какой текст вы хотите разослать?")


@bot.message_handler(state=Admin.advertising_text, func=lambda message: message.from_user.id == int(admin_id))
def send_advert_text(message: Message):
    bot.set_state(message.from_user.id, Admin.after, message.chat.id)
    counter = 0
    for uid in get_userid_list():
        time.sleep(0.3)
        try:
            # Попытка отправить сообщение
            bot.send_message(uid, f'{message.text}')
            bot.send_message(uid, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                             reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))
            counter += 1
        except telebot.apihelper.ApiException as e:
            update_unsubscribe_date(uid, int(datetime.now().timestamp()), str(e))
    bot.send_message(message.from_user.id, f'сообщени доставлено {counter} пользователям')
# ==========

@bot.callback_query_handler(state=Admin.advertising, func=lambda query: query.data == 'image+text' and query.from_user.id == int(admin_id))
def ask_image_description(call: CallbackQuery):
    bot.set_state(call.from_user.id, Admin.advertising_image_description, call.message.chat.id)
    bot.send_message(call.from_user.id, "Введите описание картинки?")
    # тут кнопка отмены

@bot.message_handler(state=Admin.advertising_image_description, func=lambda query: query.from_user.id == int(admin_id))
def get_image_description(message: Message):
    bot.set_state(message.from_user.id, Admin.advertising_image, message.chat.id)
    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        data['advertising_image_description'] = message.text
    bot.send_message(message.from_user.id, "Какое изображение вы хотите приложить?")
    # тут кнопка отмены



@bot.message_handler(content_types=['photo'], state=Admin.advertising_image)
def get_advertising_image(message: Message):
    largest_photo = message.photo[-1]
    bot.send_message(message.from_user.id, "Рассылаемое сообщение будет выглядеть так:")
    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        bot.send_photo(message.from_user.id, photo=largest_photo.file_id, caption=f"{data['advertising_image_description']}")
        data['advertising_image'] = {
            'file_id': largest_photo.file_id,
            'width': largest_photo.width,
            'height': largest_photo.height,
            'file_size': largest_photo.file_size
            }
    bot.send_message(message.from_user.id, 'выбери действие', reply_markup=default_kb_inline(['отправить', 'изменить', 'отмена (не работает)'], ['send_advert', 'image+text', 'var3']))


@bot.callback_query_handler(state=Admin.advertising_image, func=lambda query: query.data == 'send_advert' and query.from_user.id == int(admin_id))
def send_advert_text(call: CallbackQuery):
    bot.set_state(call.from_user.id, Admin.after, call.message.chat.id)
    counter = 0
    for uid in get_userid_list():
        time.sleep(0.3)
        try:
            with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
            # Попытка отправить сообщение
                bot.send_photo(uid, photo=data['advertising_image']['file_id'],
                               caption=f"{data['advertising_image_description']}")
            bot.send_message(uid, 'Для продолжения нажми на кнопку или выбери что-то из меню',
                             reply_markup=default_kb_inline(['Кукушка сколько мне лет?'], ['print_result']))
            counter += 1
        except telebot.apihelper.ApiException as e:
            update_unsubscribe_date(uid, int(datetime.now().timestamp()), str(e))
    bot.send_message(call.from_user.id, f'сообщени доставлено {counter} пользователям')




#тут будет рассылка галереи, галереи с описанием и другое...
