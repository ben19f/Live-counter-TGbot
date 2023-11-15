from telebot.handler_backends import State, StatesGroup


class Admin(StatesGroup):
    advertising = State()
    individual_id = State()
    individual_text = State()
    after = State()

