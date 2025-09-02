from telebot.types import Message
from reply_bot.reply import gen_marcup
from loader import bot




@bot.message_handler(commands=['start'])
def start(message: Message) -> None:
    """Функция-обработчик, получающая от пользователя команду о начале работы.

    bot.send_message - отправялется сообщение пользователю в чат,а так же предлагает кнопки для выбора действий.
    bot.set_state(message.chat.id,None) - в случае если были допущены ошибки при работе с пользователем,
                        то при нажатии кнопки /start состояние сбрасывается."""
    bot.send_message(message.from_user.id, f'Приветствуем вас, {message.from_user.first_name}!'
                                          f'\nЯ бот "Кинопоиска",c моей помощью вы сможете быстро '
                                          f'находить информацию об интересующих вас фильмах или сериалах.'
                                          f'\nДля более удобного поиска я подготовил для вас интерфейс.',
                     reply_markup=gen_marcup([' Поиск фильмов и сериалов по названию.',
                                              'Поиск фильмов и сериалов по рейтингу.',
                                              'Поиск фильмов и сериалов по бюджету.',
                                              'Просмотр истории поиска фильмов и сериалов.']))

    bot.set_state(message.chat.id, None)



@bot.message_handler(commands=['help'])
def help_bot(message: Message):
    text = (f'{message.from_user.first_name},приветсвуем вас в нашем боте!'
            f'\nБот умеет:'
            f'\n1 - Искать фильмы и сериалы по названию.'
            f'\n2 - Искать фильмы и сериалы по рейтингу.'
            f'\n3 - Искать фильмы и сериалы по бюджету.'
            f'\n4 - Выводить историю ваших запросов.'
            f'\n'
            f'\nЧтобы приступить необходимо ввести команду /start.'
            f'\nТак же чтобы начать заново необходимо ввести команду /start')
    bot.send_message(message.from_user.id,text)


