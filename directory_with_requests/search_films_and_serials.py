from loader import bot
from config import config_python_bot
import requests
import json


"""
    Данный файл отправляет запрос API кинопоиска для получения фильмов по названию.
    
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

def search(list_parametres):
    """Функция поиска, которая составялет запрос на сервер и парсит данные.

    Параметры:

    1.list_paprametres - список, который принимает функция и разбивает его на несколько частей:
        1.1 name_film - название фильма,
        1.2 ganre_film - жанр фильма,
        1.3 count_films - кол-во фильмов выводимых для пользователя.
        Примечание: ВСЕ ЭТИ ДАННЫЕ ЗАПРАШИВАЮТСЯ У ПОЛЬЗОВАТЛЯ В ОБРАБОТЧИКЕ handlers_search_films_or_serials.

    2.headers - словарь, хранящий ключ как параметр, который необходим при запросе на сервер.
        2.1 X-API-KEY - параметр
        2.2 config_python_bot.API_MOVIE_KEY - значение этого ключа, полученного из бибилиотки config_python_bot(
                    Описание работы config_python_bot вы можете посмотреть в директории config).

    3.params - словарь, хранящий данные для точного запроса данных с API-сервера.
        3.1 limit - кол-во фильмов, которые пользователь решил увидеть.
        3.2 query - название фильма,которое выбрал пользователь.

    4. responce - переменная, в которой будут хранится данные полуенные после запроса на API-сервер.
        4.1 if responce.status_code != 200:
                return False - важная деталь проверки после запроса, если статус не равен 200, то программа выдаст
                ошибку. Если же все нормально, то код начнет работу по поиску фильма.
    """

    name_film, ganre_film, count_films = list_parametres
    headers = {
    'X-API-KEY': config_python_bot.API_MOVIE_KEY
    }

    params = {
        'limit': count_films,
        'query': name_film
    }
    responce = requests.get('https://api.kinopoisk.dev/v1.4/movie/search?page=1',
                                headers=headers,
                                params=params)
    if responce.status_code != 200:
        return False
    else:
        films_list = []
        data = json.loads(responce.text)
        for i_data in data:
            if i_data == 'docs':
                for i_name_key in data[i_data]:

                    list_ganre = list()
                    for i_ganre in i_name_key['genres']:
                        if isinstance(i_ganre,dict):
                            for i_key,i_value in i_ganre.items():
                                list_ganre.append(i_value)
                    if not i_name_key.get('name'):
                        continue

                    if not i_name_key.get('description'):
                        continue

                    if not i_name_key.get('poster'):
                        continue

                    time_dictionary = dict()

                    time_dictionary['Название'] = i_name_key['name']
                    time_dictionary['Описание'] = i_name_key['description']
                    time_dictionary['Рейтинг'] = i_name_key['rating']['imdb']
                    time_dictionary['Год производства'] = i_name_key['year']
                    time_dictionary['Жанр'] = ', '.join(list_ganre)
                    if not i_name_key.get('ageRating'):
                        time_dictionary['Возрастной рейтинг'] = 'Не указано'
                    else:
                        time_dictionary['Возрастной рейтинг'] = i_name_key['ageRating']
                    time_dictionary['Постер'] = i_name_key['poster']['url']
                    films_list.append(time_dictionary)

    return films_list


