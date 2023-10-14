from peewee import SqliteDatabase, Model, AnyField, IntegerField
from config_data.config import DATABASE_LOCATION

db = SqliteDatabase(f'{DATABASE_LOCATION}/botinfo_lc.db')


class Subscribers(Model):
    id = IntegerField()
    subscriber_id = IntegerField()
    subscriber_nickname = AnyField()
    subscribe_date = AnyField()
    unsubscribe_date = AnyField()
    birthday_date = AnyField()
    birth_time = AnyField()
    last_phrase_id = IntegerField()
    response_day = IntegerField()
    response_date = AnyField()
    counter_reports = AnyField()
    timezone = AnyField()
    notification_period = AnyField()

    class Meta:
        database = db
        table_name = 'Subscribers'


# class SubscribersInfo(Model):
#     id = IntegerField()
#     date_dismissal = AnyField()
#     period_type = IntegerField()
#     last_phrase_id = IntegerField()
#     current_status = AnyField()
#     response_day = IntegerField()
#     counter_reports = AnyField()
#     class Meta:
#         database = db
#         table_name = 'Subscribers_info'

class Phrases(Model):
    id = IntegerField()
    test = AnyField()

    class Meta:
        database = db
        table_name = 'Phrases'


def add_subscriber(tg_id, tg_username, registration_date):
    # Создание и сохранение записи
    record_exists = Subscribers.select().where(Subscribers.subscriber_id == tg_id).exists()
    if not record_exists:
        new_entry = Subscribers.create(subscriber_id=tg_id,
                                       subscriber_nickname=tg_username,
                                       subscribe_date=registration_date
                                       )


def update_subscriber_info(subscriber_id, birthday_date, timezone):
    record_to_update = Subscribers.get(Subscribers.subscriber_id == subscriber_id)
    record_to_update.birthday_date = birthday_date
    record_to_update.timezone = timezone
    record_to_update.birth_time = '00:01'
    record_to_update.save()


def update_unsubscribe_date(tg_id, date, error_text):
    record_to_update = Subscribers.get(Subscribers.subscriber_id == tg_id)

    if 'bot was blocked by the user' in str(error_text):
        record_to_update.unsubscribe_date = date
    else:
        old_data = record_to_update.unsubscribe_date
        if old_data is None:
            record_to_update.unsubscribe_date = 0
        else:
            record_to_update.unsubscribe_date = int(old_data) + 1
    record_to_update.save()
    # old_data = record_to_update.unsubscribe_date
    # if old_data is None:
    #     record_to_update.unsubscribe_date = 0
    # else:
    #     record_to_update.unsubscribe_date = int(old_data) + 1
    # record_to_update.save()


def add_request_to_tab(subscriber_id) -> None:
    '''
    Функция для счетчика
    получает айди абонента и увеличивает количество запросов на 1
    :param soldier_id:
    :return: None
    '''
    record_to_update = Subscribers.get(Subscribers.subscriber_id == subscriber_id)
    current_value = record_to_update.response_day
    if current_value is None:
        current_value = 0
    new_value = current_value + 1
    record_to_update.response_day = new_value
    record_to_update.save()


def add_report_to_tab(subscriber_id, current_date):
    '''
    фенкция получает id того кто хочет сообщить об ошибке
    и текущую дату и заносит дату последнего отчета в таблицу
    :param soldier_id:
    :return:
    '''
    record_to_update = Subscribers.get(Subscribers.id == subscriber_id)
    record_to_update.counter_reports = current_date
    record_to_update.save()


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
        # print(sinfo)
        return sinfo
    else:
        return None
