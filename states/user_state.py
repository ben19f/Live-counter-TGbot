from telebot.handler_backends import State, StatesGroup


class Subscriber(StatesGroup):
    user_id = State()
    user_nickname = State()
    birthday_date = State()
    birthtime = State()
    subscribe_date = State()
    unsubscribe_date = State()
    report_problem = State()

