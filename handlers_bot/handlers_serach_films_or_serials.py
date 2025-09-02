import datetime
import os
import json
import reply_bot.reply
from telebot.types import Message
from states.handler_states import UserState
from directory_with_requests.search_films_and_serials import search
from loader import bot, history_dictionary
@bot.message_handler(func=lambda message:message.text=='Поиск фильмов и сериалов по названию.')
def info_serials_and_films(message: Message) -> None:
    """ Функция-обработчик, принимающая сообщение от пользователя для смены состояния выбора.

            Параметры:
               1. bot.send_message - просим пользователя ввести название фильма или сериала,а так же удаляем клавиатуру.
               2. bot.set_state - меняем состояние пользователя, в нашем случае, название фильма или сериала.
    """

    bot.send_message(message.from_user.id, 'Введите название фильма/сериала: ',
                     reply_markup=reply_bot.reply.ReplyKeyboardRemove())
    bot.set_state(message.from_user.id, UserState.name_serials_or_films, message.chat.id)


@bot.message_handler(state=UserState.name_serials_or_films)
def user_name_films(message: Message) -> None:
    """Функция-обработчик, приниамющая сообщение от пользователя и меняющая состояние.

            Параметры:
                1.name_films_or_serial = message.text - сохраянем сообщение от пользователя в переменную
                2.bot.send_message - просим пользователя ввести жанр фильма или сериала
                3.bot.set_state - меняем состояние пользователя, в нашем сулчае на выбор жанра.
                4.with bot.retrieve_data(message.from_user.id) as history_enter:
                    history_enter['Название сериала или фильма'] = name_films_or_serial - - орагизуем временное хранилище.
                    В дальнейшем нам это понадобится для составления запросов API.
    """
    name_films_or_serial = message.text
    bot.send_message(message.from_user.id,'Введите жанр (пример: "драма", "комедия", "мелодрама", "ужасы"): ')
    bot.set_state(message.from_user.id,UserState.ganre,message.chat.id)

    with bot.retrieve_data(message.from_user.id) as history_enter:
        history_enter['Название сериала или фильма'] = name_films_or_serial

@bot.message_handler(state=UserState.ganre)
def user_ganre_films(message: Message) -> None:
    """Функция-обработчик, прнимающая сообщение от пользователя и меняющая состояние.

        Параметры:
            1.name_ganre_user = message.text.lower() - сохраняем в переменную сообщение от пользователя.
            2.bot.send_message - просим пользователя ввести кол-во вариантов для поиска.
            3.bot.set_state - меняем состояние пользоваетля в нашем случае, кол-во фильмов или сериалов.
            4.with bot.retrieve_data(message.from_user.id) as history_enter:
                history_enter['Жанр'] = name_ganre_user - - орагизуем временное хранилище.
                    В дальнейшем нам это понадобится для составления запросов API.
            """
    name_ganre_user = message.text.lower()
    bot.send_message(message.from_user.id, 'Теперь введите желаемое кол-во вариантов для результата вашего поиска.')
    bot.set_state(message.from_user.id, UserState.count_films, message.chat.id)

    with bot.retrieve_data(message.from_user.id) as history_enter:
        history_enter['Жанр'] = name_ganre_user

@bot.message_handler(state=UserState.count_films)
def user_count_films(message: Message) -> None:
    """Функция-обработчик, принимающая сообщение от пользователя.

        Параметры:

            1.count_films = message.text - сохраняем сообщение от пользователя в переменную.
            2.bot.send_message - отправялем сообщение пользователю.
            3.with bot.retrieve_data(message.from_user.id) as history_enter:
                history_enter['Кол-во фильмов или сериалов для поиска'] = count_films - - орагизуем временное хранилище.
                    В дальнейшем нам это понадобится для составления запросов API.
    """
    count_films = message.text
    bot.send_message(message.from_user.id,f'{message.from_user.first_name},благодарим за предоставленную информацию!'
                                          f'\nНачинаем поиск по вашему запросу... ')


    with bot.retrieve_data(message.from_user.id) as history_enter:
        history_enter['Кол-во фильмов или сериалов для поиска'] = count_films


    text = (f'\n___Инфрмация о поиске___\n'
            f'\nНазвание : {history_enter['Название сериала или фильма']}'
            f'\nЖанр: {history_enter['Жанр']}'
            f'\nКол-во вариантов для поиска: {history_enter['Кол-во фильмов или сериалов для поиска']}'
            f'\n_______________________\n')
    bot.send_message(message.from_user.id,f'{message.from_user.first_name},вот ваши критерии запроса:'
                                          f'\n{text}'
                                          f'\nЕсли есть ошибки или хотите изменить параметры поиска, введите /start')

    results = search([history_enter['Название сериала или фильма'],
                     history_enter['Жанр'], count_films])

    if results:
        for film in results:
            text = (f"\nНазвание: {film['Название']}"
                    f"\nРейтинг: {film['Рейтинг']}"
                    f"\nГод производства: {film['Год производства']}"
                    f"\nЖанр: {film['Жанр']}"
                    f"\nВозрастной рейтинг: {film['Возрастной рейтинг']}"
                    f"\nОписание: {film['Описание']}")


            if len(text) > 1024:
                text = text[:1021] + '...'
            poster = film['Постер']
            bot.send_photo(message.chat.id, poster, caption=text)

            requests_date = str(datetime.date.today())

            if message.from_user.id not in history_dictionary:
                history_dictionary[message.from_user.id] = {}

            if requests_date not in history_dictionary[message.from_user.id]:
                history_dictionary[message.from_user.id][requests_date] = [
                    {
                        'Название': film['Название'],
                        'Рейтинг': film['Рейтинг'],
                        'Год производства': film['Год производства'],
                        'Жанр': film['Жанр'],
                        'Возрастной рейтинг': film['Возрастной рейтинг'],
                        'Описание': film['Описание'],
                        'poster': poster
                    }
                ]
            else:
                history_dictionary[message.from_user.id][requests_date].append({
                    'Название': film['Название'],
                    'Рейтинг': film['Рейтинг'],
                    'Год производства': film['Год производства'],
                    'Жанр': film['Жанр'],
                    'Возрастной рейтинг': film['Возрастной рейтинг'],
                    'Описание': film['Описание'],
                    'poster': poster
                })

            if not os.path.exists('history_search.json'):
                # Создаем файл, если его нет, и записываем текущие данные
                with open('history_search.json', 'w', encoding='utf-8') as file:
                    json.dump(history_dictionary, file, ensure_ascii=False, indent=4)
            else:
                # Загружаем существующие данные и обновляем
                with open('history_search.json', 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    if isinstance(data, dict):
                        if str(message.from_user.id) not in data:
                            data[str(message.from_user.id)] = {}
                        if requests_date not in data[str(message.from_user.id)]:
                            data[str(message.from_user.id)][requests_date] = [
                                {
                                    'Название': film['Название'],
                                    'Рейтинг': film['Рейтинг'],
                                    'Год производства': film['Год производства'],
                                    'Жанр': film['Жанр'],
                                    'Возрастной рейтинг': film['Возрастной рейтинг'],
                                    'Описание': film['Описание'],
                                    'poster': poster
                                }
                            ]
                        else:
                            data[str(message.from_user.id)][requests_date].append({
                                'Название': film['Название'],
                                'Рейтинг': film['Рейтинг'],
                                'Год производства': film['Год производства'],
                                'Жанр': film['Жанр'],
                                'Возрастной рейтинг': film['Возрастной рейтинг'],
                                'Описание': film['Описание'],
                                'poster': poster
                            })
                # Перезаписываем файл с обновлёнными данными
                with open('history_search.json', 'w', encoding='utf-8') as file:
                    json.dump(data, file, ensure_ascii=False, indent=4)

    else:
        bot.send_message(message.from_user.id, f"По вашему запросу ничего не найдено."
                                               f"\nЧтобы начать заново введите команду /start")
        