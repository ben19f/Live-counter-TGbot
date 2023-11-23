import os
from dotenv import load_dotenv, find_dotenv

# для пайчарм
# dotenv_path = './outside/.env'
# для докера
dotenv_path = '/app/outside/.env'


if not find_dotenv(dotenv_path):
    exit("Переменные окружения не загружены т.к отсутствует файл .env")
else:
    load_dotenv(dotenv_path)


BOT_TOKEN = os.getenv("BOT_TOKEN")
RAPID_API_KEY = os.getenv("RAPID_API_KEY")
DEFAULT_COMMANDS = (
    ("start", "Запустить/перезапустить бота"),
    ("help", "Вывести справку"),
    ("back_button", "Кукушка сколько мне лет? (на случай когда пропала кнопка)"),
    ("report_problem", "Написать администратору о проблеме")
)

DATABASE_LOCATION = os.getenv("DATABASE_LOCATION")

admin_id = os.getenv("ADMIN_ID")

report_admin_id = os.getenv("REPORT_ADMIN")

PHOTO_LOCATION = os.getenv("PHOTO_LOCATION")
LOGFILES_LOCATION = os.getenv("LOGFILES_LOCATION")
SOURCE_MAX_AGE = os.getenv("SOURCE_MAX_AGE")
MAX_AGE = os.getenv("MAX_AGE")
