import datetime
import os
import json
import reply_bot.reply
from telebot.types import Message
from states.handler_state_by_rating import RatingState
from directory_with_requests.search_films_rating import search_by_rating
from loader import bot, history_dictionary


@bot.message_handler(func=lambda message: message.text == 'Поиск фильмов и сериалов по рейтингу.')
def search_films_rating(message:Message):
    """Функция-обработчик, принимающая определенное сообщение, отправенное пользоватедеим в виде кнопки.
            Параметры:
                    1.send_message - отправялет сообщение пользователю с правом выбора поиска фильма или сериала.
                    2.set_state - меняет состояние пользователя, в нашем случаем, выбор фильма или сериала.
         """
    bot.send_message(message.from_user.id,'Что будем искать (Фильм,Сериал):',
                     reply_markup=reply_bot.reply.ReplyKeyboardRemove())
    bot.set_state(message.from_user.id,RatingState.choise_user_seraials_or_films, message.chat.id)


@bot.message_handler(state=RatingState.choise_user_seraials_or_films)
def handler_choise_films_or_serials_1(message: Message):
    """Функция-обработичк, принимающая  сообщение от пользователя для смены состояния выбора.
        Параметры:
            1. if message.text.lower() in ['фильм','сериал']: - проверяет, что ввел пользователь.
            2.user_choise_serails_of_films = message.text - инициализируем переменную, которая будет хранить выбор пользователя.
            3. bot.send_message - отправялем сообщение пользователю, с запросом на воод жанра.
            4.bot.set_state - меняем состояние пользователя, в нашем случае, выбор жанра.
            5.with bot.retrieve_data(message.from_user.id) as history_enter_2:
                history_enter_2['Тип произведения'] = user_choise_serails_of_films - орагизуем временное хранилище.
                    В дальнейшем нам это понадобится для составления запросов API.
            6.В случае неправильного ввода, просим пользователя выбрать заново сериал или фильм.
        """
    if message.text.lower() in ['фильм','сериал']:
        user_choise_serails_of_films = message.text
        bot.send_message(message.from_user.id,'Введите жанр (пример: "драма", "комедия", "мелодрама", "ужасы"): ')
        bot.set_state(message.from_user.id,RatingState.ganre_2,message.chat.id)

        with bot.retrieve_data(message.from_user.id) as history_enter_2:
            history_enter_2['Тип произведения'] = user_choise_serails_of_films
    else:
        bot.send_message(message.from_user.id,'Некорректное значение, пожалуйста попробуйте снова.'
                                              '\nЧто будем искать? (Фильм,Сериал): ')
        return

@bot.message_handler(state=RatingState.ganre_2)
def user_ganre_films_2(message: Message):
    """Функция-обработчик, принимающая сообщение от пользователя и меняющая состояние.
        Параметры:
            1.name_ganre_user - сохраянем в переменую выбор жанра пользователя.
            2.bot.send_message - Просим пользователя ввести рейтинг фильмов дл поиска.
            3.bot_set_state - переключаем состояние пользователя, в нашем случае, на выбор рейтинга.
            4.with bot.retrieve_data(message.from_user.id) as history_enter_2:
                history_enter_2['Жанр'] = name_ganre_user - орагизуем временное хранилище.
                    В дальнейшем нам это понадобится для составления запросов API.
     """
    name_ganre_user = message.text.lower()
    bot.send_message(message.from_user.id,'Введите пожалуйста рейтинг фильмов/сериалов (пример: 7, 10, 7.2-10):')
    bot.set_state(message.from_user.id,RatingState.rating_serials_or_films,message.chat.id)

    with bot.retrieve_data(message.from_user.id) as history_enter_2:
        history_enter_2['Жанр'] = name_ganre_user



@bot.message_handler(state=RatingState.rating_serials_or_films)
def user_count_films_2(message: Message):
    """Функция-обработчик, принимающая сообщение от пользователя и меняющая состояние.
        Параметры:
            1.ating_films_or_serials - сохраянем в переменую выбор рейтинга пользователя
            2.bot.send_message - Просим пользователя ввести кол-во фильмов или сериалов для поиска.
            3.bot_set_state - переключаем состояние пользователя, кол-во фильмов или сериалов.
            4.with bot.retrieve_data(message.from_user.id) as history_enter_2:
                history_enter_2['Рейтинг'] = rating_films_or_serials - орагизуем временное хранилище.
                    В дальнейшем нам это понадобится для составления запросов API.
                    """
    rating_films_or_serials = message.text
    bot.send_message(message.from_user.id,'Введите кол-во фильмов/сериалов для поиска: ')
    bot.set_state(message.from_user.id,RatingState.count_films_2,message.chat.id)


    with bot.retrieve_data(message.from_user.id) as history_enter_2:
        history_enter_2['Рейтинг'] = rating_films_or_serials

@bot.message_handler(state=RatingState.count_films_2)
def count_state_user(message: Message):
    """Функция-обработчик, принимающая сообщение от пользователя для смены состояния выбора.
            Параметры:
                1.if message.text.isdigit() - проверяет чтобы кол-во фильмов состояло из цифр.

                2.count_films_2 = message.text - сохраянет данные введеные пользователем в переменную.

                3.send_message - отправялет сообщение пользователю, что поиск начался.
                4.with bot.retrieve_data(message.from_user.id) as history_enter_3:
                    history_enter_2['Кол-во произведений'] = count_films_2 - орагизуем временное
                    хранилище.
                    В дальнейшем нам это понадобится для составления запросов API.

                5.results_2 = search_by_budget([history_enter_2['Тип произведения'],
                        history_enter_2['Жанр'],history_enter_2['Рейтинг'], count_films_3]) - вот тут используем наше
                        временное хранилище,
                        откуда берем данные пользователя.
                """

    if message.text.isdigit():
        count_films_2 = message.text

        with bot.retrieve_data(message.from_user.id) as history_enter_2:
            history_enter_2['Кол-во произведений'] = count_films_2

        bot.send_message(message.from_user.id, f'{message.from_user.first_name},благодарим за предоставленную '
                                               f'информацию.'
                                               f'\nНачинаем поиск по вашему запросу...')


        results_2 = search_by_rating([history_enter_2['Тип произведения'],history_enter_2['Жанр'], history_enter_2[
            'Рейтинг'], count_films_2,])

        if results_2:
            for i_info in results_2:
                text = (f'\nНазвание: {i_info['Название']}'
                          f'\nРейтинг: {i_info['Рейтинг']}'
                          f'\nГод производства: {i_info['Год производства']}'
                          f'\nЖанр: {i_info['Жанр']}'
                          f'\nВозрастной рейтинг: {i_info['Возрастной рейтинг']}'
                          f'\nОписание: {i_info['Описание']}')

                if len(text) > 1024:
                    text = text[:1021] + '...'
                poster = i_info['Постер']

                bot.send_photo(message.chat.id, poster, caption=text)

                requests_date = str(datetime.date.today())
                if message.from_user.id not in history_dictionary:
                    history_dictionary[message.from_user.id] = {}

                if requests_date not in history_dictionary[message.from_user.id]:
                    history_dictionary[message.from_user.id][requests_date] = [
                        {
                            'Название': i_info['Название'],
                            'Рейтинг': i_info['Рейтинг'],
                            'Год производства': i_info['Год производства'],
                            'Жанр': i_info['Жанр'],
                            'Возрастной рейтинг': i_info['Возрастной рейтинг'],
                            'Описание': i_info['Описание'],
                            'poster': poster
                        }
                    ]
                else:
                    history_dictionary[message.from_user.id][requests_date].append({
                        'Название': i_info['Название'],
                        'Рейтинг': i_info['Рейтинг'],
                        'Год производства': i_info['Год производства'],
                        'Жанр': i_info['Жанр'],
                        'Возрастной рейтинг': i_info['Возрастной рейтинг'],
                        'Описание': i_info['Описание'],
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
                                        'Название': i_info['Название'],
                                        'Рейтинг': i_info['Рейтинг'],
                                        'Год производства': i_info['Год производства'],
                                        'Жанр': i_info['Жанр'],
                                        'Возрастной рейтинг': i_info['Возрастной рейтинг'],
                                        'Описание': i_info['Описание'],
                                        'poster': poster
                                    }
                                ]
                            else:
                                data[str(message.from_user.id)][requests_date].append({
                                    'Название': i_info['Название'],
                                    'Рейтинг': i_info['Рейтинг'],
                                    'Год производства': i_info['Год производства'],
                                    'Жанр': i_info['Жанр'],
                                    'Возрастной рейтинг': i_info['Возрастной рейтинг'],
                                    'Описание': i_info['Описание'],
                                    'poster': poster
                                })
                    # Перезаписываем файл с обновлёнными данными
                    with open('history_search.json', 'w', encoding='utf-8') as file:
                        json.dump(data, file, ensure_ascii=False, indent=4)

        else:
            bot.send_message(message.from_user.id, 'По вашему запросу ничего не найдено')
