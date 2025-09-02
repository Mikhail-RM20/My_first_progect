from telebot.types import ReplyKeyboardMarkup,KeyboardButton, ReplyKeyboardRemove


def gen_marcup(list_keyboard):
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    for i_board in list_keyboard:
        button = KeyboardButton(text=i_board)
        keyboard.add(button)
    return keyboard

