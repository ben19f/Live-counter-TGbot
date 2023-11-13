from telebot.types import Message
from keyboards.inline.default_inline import default_kb_inline
from loader import bot


@bot.message_handler(commands=["start"])
def bot_start(message: Message):
    bot.reply_to(message, f"Привет, {message.from_user.full_name}!")
    bot.send_message(message.chat.id, "Этот бот:\n"
                                      "- Посчитает сколько тебе лет\n"
                                      "- Расскажет сколько дней часов и минут ты прожил\n"
                                      "- Напомнит сколько дней осталось до дня рождения\n"
                                      "- Посчитает 'сколько тебе осталось' согласно статистике по стране\n"
                                      "- Расскажет интересные цитаты и поговорки",
                     reply_markup=default_kb_inline(['Заполнить дату рождения'], ['start_registration']))
