from peewee import SqliteDatabase, Model, AnyField
from config_data.config import DATABASE_LOCATION
db = SqliteDatabase(f'{DATABASE_LOCATION}/botinfo.db')


class Subscribers(Model):
    # id = AnyField()
    subscriber_id = AnyField()
    subscriber_username = AnyField()
    subscribe_date = AnyField()
    unsubscribe_date = AnyField()

    class Meta:
        database = db
        table_name = 'Subscribers'


class SubscribersInfo(Model):
    id = AnyField()
    date_dismissal = AnyField()
    period_type = AnyField()

    class Meta:
        database = db
        table_name = 'Subscribers_info'




def add_subscriber(tg_id, tg_username, registration_date):
    # Создание и сохранение записи
    record_exists = Subscribers.select().where(Subscribers.subscriber_id == tg_id).exists()
    if not record_exists:
        new_entry = Subscribers.create(subscriber_id=tg_id,
                                       subscriber_username=tg_username,
                                       subscribe_date=registration_date
                                       )


def update_subscriber_info(tg_id, date_dismissal, period_type):
    query = Subscribers.select().where(Subscribers.subscriber_id == tg_id)
    id_value = query.get().id
    record_to_update = SubscribersInfo.get(SubscribersInfo.id == id_value)
    record_to_update.date_dismissal = date_dismissal
    record_to_update.period_type = period_type
    record_to_update.save()


def get_dismissal(tg_id):
    note_id = Subscribers.select().where(Subscribers.subscriber_id == tg_id).get().id
    query = SubscribersInfo.select().where(SubscribersInfo.id == note_id)
    return query.get().date_dismissal
