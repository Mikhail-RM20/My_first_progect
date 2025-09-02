from telebot.handler_backends import State, StatesGroup

class UserState(StatesGroup):
    name_serials_or_films = State()
    serial_or_films = State()
    budget_serials_or_films = State()
    count_films = State()

    years_movie = State()
    ganre = State()

