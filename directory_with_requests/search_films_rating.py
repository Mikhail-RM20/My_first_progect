from loader import bot
from config import config_python_bot
import requests
import json
"""
    Данный файл отправляет запрос API кинопоиска для получения фильмов по бюджету.

    Что делает:

    1.Импортирует необходимые библиотки и файлы из других директорий.
    2.Отправялет запрос API кинопоиска, для нахождения фильма или сериала по названию.

    Параметры:

    1.config_python_bot - файл импортированный из директории config,с его помощью  составляется запрос на сервер API,
                        в нашем случае использование ключа для доступа.
    2.import requests - импортируем библиотеку, предварительно установив ее: pip install requests. Она необходима, для
                        запроса на сервер API.
    3.import json - импортируем бибилиотку для работы с HTTP - запросами и для дальнейшей работы с этими запросами.

"""

def search_by_rating(user_rating):
    """Функция поиска, которая составялет запрос на сервер и парсит данные.

            Параметры:

            1.user_rating - список, который принимает функция и разбивает его на несколько частей:
                1.1 type_films - фильм или сериал,
                1.2 name_ganre - жанр фильма,
                1.3 rating - рейтинг фильма или сериала,
                1.4 count_films - кол-во фильмов выводимых для пользователя.
            Примечание: ВСЕ ЭТИ ДАННЫЕ ЗАПРАШИВАЮТСЯ У ПОЛЬЗОВАТЛЯ В ОБРАБОТЧИКЕ handlers_films_oe_serial_by_budget.

            2.   if type_prod.lower() == 'фильм':
                        type_prod = 'movie'
                elif type_prod.lower() == 'сериал':
                    type_prod = 'tv-series' - Проверяем то, что выбрал пользователь и присваиваем новое значение type_prod.
                                            Это необходимо для того, чтобы корректно составить запрос с нужным параметром.
            3.headers - словарь, хранящий ключ как параметр, который необходим при запросе на сервер.
            3.1 X-API-KEY - параметр
            3.2 config_python_bot.API_MOVIE_KEY - значение этого ключа, полученного из бибилиотки config_python_bot(
                        Описание работы config_python_bot вы можете посмотреть в директории config).

            4.params - словарь, хранящий данные для точного запроса данных с API-сервера.
            4.1 type_films - тип продукта, который выбрал пользователь.
            4.2 name_ganre - жанр, который выбрал пользователь.
            4.3 rating - рейтинг, который выбрал пользователь.
            4.4 count_films - кол-во фильмов котороое выбрал пользователь

            5. responce - переменная, в которой будут хранится данные полуенные после запроса на API-сервер.
            5.1 if responce.status_code != 200:
                    return False - важная деталь проверки после запроса, если статус не равен 200, то программа выдаст
                    ошибку. Если же все нормально, то код начнет работу по поиску фильма.
        """
    type_films, name_ganre, rating, count_films = user_rating
    if type_films.lower() == 'фильм':
        type_films = 'movie'
    elif type_films.lower() == 'сериал':
        type_films = 'tv-series'

    headers = {
        'X-API-KEY': config_python_bot.API_MOVIE_KEY
    }

    params = {
        'type': type_films,
        'limit': count_films,
        'rating.imdb': rating,
        'genres.name': name_ganre,

    }

    response = requests.get('https://api.kinopoisk.dev/v1.4/movie?page=1',
                        headers=headers,
                        params=params
                            )
    if response.status_code != 200:
        return False
    else:
        data = json.loads(response.text)
        list_films_or_serials = []

        for i_data in data:
            if i_data == 'docs':
                for i_info_films_or_serials in data[i_data]:
                    list_ganre = []
                    for i_ganre in i_info_films_or_serials['genres']:
                        if isinstance(i_ganre,dict):
                            for i_key,i_value in i_ganre.items():
                                list_ganre.append(i_value)

                    if not i_info_films_or_serials.get('name'):
                        continue

                    if name_ganre not in list_ganre:
                        continue

                    if not i_info_films_or_serials.get('poster'):
                        continue

                    time_dictionary = dict()
                    time_dictionary['Название'] = i_info_films_or_serials['name']
                    if not i_info_films_or_serials.get('description'):
                        time_dictionary['Описание'] = 'Не указано'
                    else:
                        time_dictionary['Описание'] = i_info_films_or_serials['description']
                    time_dictionary['Рейтинг'] = i_info_films_or_serials['rating']['imdb']
                    time_dictionary['Год производства'] = i_info_films_or_serials['year']
                    time_dictionary['Жанр'] = ', '.join(list_ganre)
                    if not i_info_films_or_serials.get('ageRating'):
                        time_dictionary['Возрастной рейтинг'] = 'Не указано'
                    else:
                        time_dictionary['Возрастной рейтинг'] = i_info_films_or_serials['ageRating']
                    time_dictionary['Постер'] = i_info_films_or_serials['poster']['url']
                    list_films_or_serials.append(time_dictionary)
        return list_films_or_serials
