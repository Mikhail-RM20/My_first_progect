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

def search_by_budget(list_information):
    """Функция поиска, которая составялет запрос на сервер и парсит данные.

        Параметры:

        1.list_information - список, который принимает функция и разбивает его на несколько частей:
            1.1 type_prod - фильм или сериал,
            1.2 ganre_film - жанр фильма,
            1.3 count_films - кол-во фильмов выводимых для пользователя.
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
        4.1 limit - кол-во фильмов, которые пользователь решил увидеть.
        4.2 type_prod - тип продукта, который выбрал пользователь.
        4.3 budget_value - бюджет фильма или сериала, который выбрал пользователь.

        5. responce - переменная, в которой будут хранится данные полуенные после запроса на API-сервер.
        5.1 if responce.status_code != 200:
                return False - важная деталь проверки после запроса, если статус не равен 200, то программа выдаст
                ошибку. Если же все нормально, то код начнет работу по поиску фильма.
    """
    type_prod, user_budget, count_films = list_information
    if type_prod.lower() == 'фильм':
        type_prod = 'movie'
    elif type_prod.lower() == 'сериал':
        type_prod = 'tv-series'

    headers = {
        'X-API-KEY': config_python_bot.API_MOVIE_KEY
    }
    params = {
        'limit': count_films,
        'type': type_prod,
        'budget.value': user_budget,

    }

    responce = requests.get('https://api.kinopoisk.dev/v1.4/movie?page=1',headers=headers,params=params)
    if responce.status_code != 200:
        return False
    else:
        data = json.loads(responce.text)
        list_films_or_serials = []

        for i_data in data:
            if i_data == 'docs':
                for i_second_data in data[i_data]:
                    list_ganre = []
                    for i_ganre in i_second_data['genres']:
                        if isinstance(i_ganre, dict):
                            for i_name,name_ganre in i_ganre.items():
                                list_ganre.append(name_ganre)

                    if not i_second_data.get('name'):
                        continue

                    if not i_second_data.get('description'):
                        continue

                    if not i_second_data.get('poster'):
                        continue


                    time_dictionary = dict()

                    time_dictionary['Название'] = i_second_data['name']
                    time_dictionary['Описание'] = i_second_data['description']
                    time_dictionary['Рейтинг'] = i_second_data['rating']['imdb']
                    time_dictionary['Год производства'] = i_second_data['year']
                    time_dictionary['Жанр'] = ', '.join(list_ganre)
                    if not i_second_data.get('ageRating'):
                        time_dictionary['Возрастной рейтинг'] = 'Не указано'
                    else:
                        time_dictionary['Возрастной рейтинг'] = i_second_data['ageRating']
                    time_dictionary['Постер'] = i_second_data['poster']['url']
                    list_films_or_serials.append(time_dictionary)
        return list_films_or_serials
