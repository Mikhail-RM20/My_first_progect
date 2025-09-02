from telebot.handler_backends import State, StatesGroup

class BudgetState(StatesGroup):
    ganre_3 = State()
    serials_or_films_3 = State()
    count_films_or_serials = State()
    budget = State()