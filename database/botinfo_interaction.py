from peewee import SqliteDatabase, Model, AnyField, IntegerField
from config_data.config import DATABASE_LOCATION, LOGFILES_LOCATION
from datetime import datetime
db = SqliteDatabase(f'{DATABASE_LOCATION}/botinfo_lc.db')


class Subscribers(Model):
    tg_id = IntegerField()
    is_bot = AnyField()
    first_name = AnyField()
    last_name = AnyField()
    username = AnyField()
    language_code = AnyField()
    can_join_groups = AnyField()
    can_read_all_group_messages = AnyField()
    supports_inline_queries = AnyField()
    is_premium = AnyField()
    added_to_attachment_menu = AnyField()
    subscribe_date = AnyField()
    unsubscribe_date = AnyField()
    birthday_date = AnyField()
    birth_time = AnyField()
    last_phrase_id = IntegerField()
    response_day = IntegerField()
    response_date = AnyField()
    counter_reports = AnyField()
    counter_response = AnyField()
    response_week = AnyField()
    timezone = AnyField()
    notification_period = AnyField()

    class Meta:
        database = db
        table_name = 'Subscribers'


class Phrases(Model):
    id = IntegerField()
    test = AnyField()

    class Meta:
        database = db
        table_name = 'Phrases'


def add_subscriber(data_dict: dict) -> None:
    """
    Добавляет строку в базу данных на основе полученного словаря.
    :param data_dict: Словарь доступных данных пользователя ТГ (...from_user.to_dict()) для занесения в БД в формате {'column1_name': value1, 'column2_name': value2}.
    """
    data_dict['tg_id'] = data_dict.pop('id')
    data_dict['subscribe_date'] = int(datetime.timestamp(datetime.now()))
    record_exists = Subscribers.select().where(Subscribers.tg_id == data_dict.get('tg_id')).exists()
    if not record_exists:
        Subscribers.create(**data_dict)
    #добавить декоратор: если была ошибка в этой функции написать в логфайл!!!



def update_subscriber_info(tg_id, **kwargs):
    """
    получает tg_id  и значение с названием столбца который меняем пример:
    column_name=value
    """
    record_to_update = Subscribers.get(Subscribers.tg_id == tg_id)
    for column_name, column_value in kwargs.items():
        if hasattr(record_to_update, column_name):
            setattr(record_to_update, column_name, column_value)
        else:
            with open(f'{LOGFILES_LOCATION}/error_logs.txt', 'a') as file:
                file.write(f"Столбец {column_name} не существует в модели Srs. Обновление пропущено.\n")
    record_to_update.save()


# def update_unsubscribe_date(tg_id, date, error_text):
#     record_to_update = Subscribers.get(Subscribers.subscriber_id == tg_id)
#     if 'bot was blocked by the user' in str(error_text):
#         update_subscriber_info(tg_id, unsubscribe_date=date)
#     else:
#         old_data = record_to_update.unsubscribe_date
#         if old_data is None:
#             update_subscriber_info(tg_id, unsubscribe_date=1)
#         else:
#             update_subscriber_info(tg_id, unsubscribe_date=int(old_data) + 1)



def add_request_to_tab(subscriber_id) -> None:
    '''
    Функция для счетчика
    получает айди абонента и увеличивает количество запросов на 1
    :param soldier_id:
    :return: None
    '''
    # record_to_update = Subscribers.get(Subscribers.subscriber_id == subscriber_id)
    current_value = Subscribers.get(Subscribers.subscriber_id == subscriber_id).response_day
    if current_value is None:
        current_value = 0
    new_value = current_value + 1
    update_subscriber_info(subscriber_id, response_day=new_value)


# def add_report_to_tab(subscriber_id, current_date):
#     '''
#     фенкция получает id того кто хочет сообщить об ошибке
#     и текущую дату и заносит дату последнего отчета в таблицу
#     :param soldier_id:
#     :return:
#     '''
#     update_subscriber_info(subscriber_id, counter_reports=current_date)



def count_active_user():
    count_rows = Subscribers.select().count()
    return count_rows


def get_next_phrase(subscriber_id):
    max_fn = 53
    column_name = 'test'
    last_phrase_id = Subscribers.select().where(Subscribers.subscriber_id == subscriber_id).get().last_phrase_id
    # print(last_phrase_id)
    if last_phrase_id == None or last_phrase_id == max_fn:
        query = Subscribers.update(last_phrase_id=1).where(Subscribers.subscriber_id == subscriber_id)
        query.execute()
        current_phrase = Phrases.select().where(Phrases.id == 1).get().test
        return current_phrase
    else:
        query = Subscribers.update(last_phrase_id=last_phrase_id + 1).where(Subscribers.subscriber_id == subscriber_id)
        query.execute()
        current_phrase = Phrases.select().where(Phrases.id == last_phrase_id + 1).get().test
        return current_phrase


def get_userid_list():
    names = [subscriber.subscriber_id for subscriber in Subscribers.select()]
    return names


def get_subscriber_info(subscriber_id):
    record_exists = Subscribers.select().where(Subscribers.subscriber_id == subscriber_id).exists()
    if record_exists:
        query = Subscribers.select().where(Subscribers.subscriber_id == subscriber_id)
        sinfo = {
            'id': query.get().id,
            'subscriber_id': query.get().subscriber_id,
            'subscriber_nickname': query.get().subscriber_nickname,
            'subscribe_date': query.get().subscribe_date,
            'unsubscribe_date': query.get().unsubscribe_date,
            'birthday_date': query.get().birthday_date,
            'birth_time': query.get().birth_time,
            'last_phrase_id': query.get().last_phrase_id,
            'response_day': query.get().response_day,
            'response_date': query.get().response_date,
            'counter_reports': query.get().counter_reports,
            'timezone': query.get().timezone,
            'notification_period': query.get().notification_period
        }
        return sinfo
    else:
        return None


def get_cell_value(tg_id, *args):
    '''
    Получаем tg_id юзера и названия столбцов чьи значения хотим узнать.
    !!! Обязательно хотябы 1 arg кроме tg_id !!!
    :return : Словарь со значениями запрошенных столбцов + tg_id
    '''
    new_args_tuple = ('tg_id', *args)
    dict_values={}
    model_columns = set(Subscribers._meta.fields.keys())  # Получаем все колонки модели
    data_keys = set(new_args_tuple)  # Получаем названия из кортежа
    if data_keys.issubset(model_columns):
        for column_name in new_args_tuple:
            # result = Subscribers.select(getattr(Subscribers, column_name)).where(Subscribers.tg_id == tg_id).first()
            record = Subscribers.get(Subscribers.tg_id == tg_id)
            column_value = getattr(record, column_name)
            dict_values[f'{column_name}'] = column_value
    return dict_values



# Subscribers.create(subscriber_id=tg_id, subscriber_nickname=tg_username, subscribe_date=registration_date)
