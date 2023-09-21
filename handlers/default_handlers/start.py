from telebot.types import Message
from keyboards.inline.default_inline import default_kb_inline
from loader import bot


@bot.message_handler(commands=["start"])
def bot_start(message: Message):
    bot.reply_to(message, f"Привет боец!")
    bot.send_message(message.chat.id, "Этот бот:\n"
                                      "- Посчитает сколько дней осталось до конца службы\n"
                                      "- Расскажет сколько осталось до 'приказа'\n"
                                      # "- Напомнит твой неформальный статус военнослужащего"
                                      # "(слон, ДУХ, черпак, ..., дембель)\n"
                                      "- Расскажет о интересных традициях срочной службы в рядах ВС",
                     reply_markup=default_kb_inline(['Заполнить дату увольнения'], ['finish_date']))
