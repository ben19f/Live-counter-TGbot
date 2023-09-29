from telebot.handler_backends import State, StatesGroup


class Soldier(StatesGroup):
    soldier_id = State()
    soldier_nickname = State()
    period_type = State()
    date_dismissal = State()
    subscribe_date = State()
    unsubscribe_date = State()
    report_problem = State()

