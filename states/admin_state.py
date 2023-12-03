from telebot.handler_backends import State, StatesGroup


class Admin(StatesGroup):
    advertising = State()
    advertising_text = State()
    advertising_image_description = State()
    advertising_image = State()
    individual_id = State()
    individual_text = State()
    after = State()

