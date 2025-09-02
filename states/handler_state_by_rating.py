from telebot.handler_backends import State, StatesGroup

class RatingState(StatesGroup):
    rating_serials_or_films = State()
    choise_user_seraials_or_films = State()
    ganre_2 = State()
    count_films_2 = State()