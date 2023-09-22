from peewee import SqliteDatabase, Model, AnyField, IntegerField
from config_data.config import DATABASE_LOCATION
db = SqliteDatabase(f'{DATABASE_LOCATION}/botinfo.db')


class Subscribers(Model):
    id = IntegerField()
    subscriber_id = AnyField()
    subscriber_username = AnyField()
    subscribe_date = AnyField()
    unsubscribe_date = AnyField()

    class Meta:
        database = db
        table_name = 'Subscribers'


class SubscribersInfo(Model):
    id = IntegerField()
    date_dismissal = AnyField()
    period_type = IntegerField()
    last_phrase_id = IntegerField()
    current_status = AnyField()

    class Meta:
        database = db
        table_name = 'Subscribers_info'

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


def count_active_user():
    count_rows = Subscribers.select().count()
    return count_rows


def get_next_phrase(soldier_note_id):
    max_fn = 25
    column_name = 'test'
    last_phrase_id = SubscribersInfo.select().where(SubscribersInfo.id == soldier_note_id).get().last_phrase_id
    # print(last_phrase_id)
    if last_phrase_id == None or last_phrase_id == max_fn:
        query = SubscribersInfo.update(last_phrase_id=1).where(SubscribersInfo.id == soldier_note_id)
        query.execute()
        current_phrase = Phrases.select().where(Phrases.id == 1).get().test
        return current_phrase
    else:
        query = SubscribersInfo.update(last_phrase_id=last_phrase_id + 1).where(SubscribersInfo.id == soldier_note_id)
        query.execute()
        current_phrase = Phrases.select().where(Phrases.id == last_phrase_id + 1).get().test
        return current_phrase


def get_soldier_info(note_id):
    query = SubscribersInfo.select().where(SubscribersInfo.id == note_id)

    uinfo = {
        'subscriber_id': query.get().id,
        'date_dismisal': query.get().date_dismissal,
        'period_type': query.get().period_type,
        'last_phrsae_id': query.get().last_phrase_id,
        'current_status': query.get().current_status
    }
    return uinfo

def get_userid_list():
    names = [subscriber.subscriber_id for subscriber in Subscribers.select()]
    return names


def get_subscriber_info(tg_id):
    record_exists = Subscribers.select().where(Subscribers.subscriber_id == tg_id).exists()
    if record_exists:
        query = Subscribers.select().where(Subscribers.subscriber_id == tg_id)
        sinfo = {
            'note_id': query.get().id,
            'tg_id': tg_id,
            'tg_username': query.get().subscriber_username,
            'subscribe_date': query.get().subscribe_date,
            'unsubscribe_date': query.get().unsubscribe_date
            }
        return sinfo
    else:
        return None
