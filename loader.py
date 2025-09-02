from telebot import TeleBot
from config import config_python_bot
from telebot.storage import StateMemoryStorage
import datetime

storage = StateMemoryStorage()
bot = TeleBot(token=config_python_bot.API_TELEBOT_KEY, state_storage=storage)

history_dictionary = {}
from handlers_bot import handlers
from handlers_bot import handlers_serach_films_or_serials
from handlers_bot import handlers_search_by_rating
from handlers_bot import handlers_films_or_serials_by_budget
from handlers_bot import handlers_the_history