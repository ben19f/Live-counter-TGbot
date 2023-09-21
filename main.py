from loader import bot
import handlers  # noqa
from utils.set_bot_commands import set_default_commands

# from database.botinfo_interaction import Subscribers

# для комита
if __name__ == "__main__":
    set_default_commands(bot)
    bot.infinity_polling()
