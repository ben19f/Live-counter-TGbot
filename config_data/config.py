import os
from dotenv import load_dotenv, find_dotenv

if not find_dotenv():
    exit("Переменные окружения не загружены т.к отсутствует файл .env")
else:
    load_dotenv()


BOT_TOKEN = os.getenv("BOT_TOKEN")
RAPID_API_KEY = os.getenv("RAPID_API_KEY")
DEFAULT_COMMANDS = (
    ("start", "Запустить/перезапустить бота"),
    ("help", "Вывести справку"),
    ("sdo", "Сколько дедушке осталось? (на случай когда пропала кнопка)"),
    ("report_problem", "Написать администратору о проблеме")
)

DATABASE_LOCATION = os.getenv("DATABASE_LOCATION")

demobilization_spring = '27-03'
demobilization_autumn = '27-09'

admin_id = os.getenv("ADMIN_ID")

report_admin_id = os.getenv("REPORT_ADMIN")
