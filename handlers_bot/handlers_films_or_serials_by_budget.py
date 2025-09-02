import datetime
import os
import json
import reply_bot.reply
from telebot.types import Message
from states.state_handler_for_budget_search import BudgetState
from directory_with_requests.search_films_and_serials_by_budget import search_by_budget

from loader import bot, history_dictionary

@bot.message_handler(func=lambda message: message.text == 'Поиск фильмов и сериалов по бюджету.')
def handler_budget(message: Message):
    """Функция-обработчик, принимающая определенное сообщение, отправленное пользователем в виде кнопки.
        Параметры:
                1. send_message - отправляет сообщение пользователю с выбором поиска фильма или сериала.
                2. set_state - меняет состояние пользователя, в нашем случае, выбор типа произведения (фильм или сериал).
     """
    bot.send_message(message.from_user.id, 'Что будем искать (Фильм,Сериал): ',
                     reply_markup=reply_bot.reply.ReplyKeyboardRemove())
    bot.set_state(message.from_user.id, BudgetState.serials_or_films_3, message.chat.id)

@bot.message_handler(state=BudgetState.serials_or_films_3)
def handler_choise_serials_or_films_2(message: Message):
    """Функция-обработчик, принимающая сообщение от пользователя для смены состояния выбора.
        Параметры:
                1.if message.text.lower() in ['фильм', 'сериал']:
                    user_choise_serails_of_films = message.text - проверяет что ввел пользователь и инициализирует
                    переменную,сохраняя в нее выбор.

                2.with bot.retrieve_data(message.from_user.id) as history_enter_3:
                    history_enter_3['Тип произведения'] = user_choise_serails_of_films - орагизуем временное хранилище.
                    В дальнейшем нам это понадобится для составления запросов API.

                3.send_message - отправялет сообщение пользователю с правом выбора бюджета для поиска фильма или
                            сериала.
                4.set_state - меняет состояние пользователя, в нашем случаем, выбор бюджета.
                """
    if message.text.lower() in ['фильм', 'сериал']:
        user_choise_serails_of_films = message.text

        with bot.retrieve_data(message.from_user.id) as history_enter_3:
            history_enter_3['Тип произведения'] = user_choise_serails_of_films

        bot.send_message(message.from_user.id, 'Введите пожалуйста искомый бюджет(пример: 10000-1000000, 6000000): ')
        bot.set_state(message.from_user.id, BudgetState.budget, message.chat.id)
    else:
        bot.send_message(message.from_user.id, 'Некорректное значение, пожалуйста попробуйте снова.'
                                               '\nЧто будем искать? (Фильм,Сериал): ')
        return


@bot.message_handler(state=BudgetState.budget)
def user_budget_choise(message: Message):
    """Функция-обработчик, принимающая сообщение от пользователя для смены состояния выбора.
         Параметры:
                1.user_budget - сохраняем введеный пользователем бюджет

                2.with bot.retrieve_data(message.from_user.id) as history_enter_3:
                    history_enter_3['Бюджет'] = user_budget - орагизуем временное хранилище.
                    В дальнейшем нам это понадобится для составления запросов API.

                3.send_message - отправялет сообщение пользователю с правом выбора кол-ва поиска фильмов или
                                сериалов.
                4.set_state - меняет состояние пользователя, в нашем случаем, выбор кол-ва фильмов или сериалов.
                    """
    user_budget = message.text

    with bot.retrieve_data(message.from_user.id) as history_enter_3:
        history_enter_3['Бюджет'] = user_budget

        bot.send_message(message.from_user.id, 'Введите кол-во фильмов или сериалов для поиска: ')
        bot.set_state(message.from_user.id, BudgetState.count_films_or_serials, message.chat.id)

@bot.message_handler(state=BudgetState.count_films_or_serials)
def count_state_user_3(message: Message):
    """Функция-обработчик, принимающая сообщение от пользователя для смены состояния выбора.
            Параметры:
                1.if message.text.isdigit() - проверяет чтобы кол-во фильмов состояло из цифр.

                2.count_films_3 = message.text - сохраянет данные введеные пользователем в переменную.

                3.send_message - отправялет сообщение пользователю, что поиск начался.
                4.with bot.retrieve_data(message.from_user.id) as history_enter_3:
                    history_enter_3['Кол-во произведений'] = count_films_3 - орагизуем временное
                    хранилище.
                    В дальнейшем нам это понадобится для составления запросов API..

                5.results_3 = search_by_budget([history_enter_3['Тип произведения'],
                        history_enter_3['Бюджет'], count_films_3]) - вот тут используем наше временное хранилище,
                        откуда берем данные пользователя

                    """
    if message.text.isdigit():
        count_films_3 = message.text
        bot.send_message(message.from_user.id,f'{message.from_user.first_name},благодарим за предоставленную '
                                              f'информацию.'
                                              f'\nНачинаем поиск по вашему запросу...')
        with bot.retrieve_data(message.from_user.id) as history_enter_3:
            history_enter_3['Кол-во произведений'] = count_films_3

        results_3 = search_by_budget([history_enter_3['Тип произведения'], history_enter_3['Бюджет'], count_films_3])

        if results_3:
            for films in results_3:
                text = (f"\nНазвание: {films['Название']}"
                         f"\nРейтинг: {films['Рейтинг']}"
                         f"\nГод производства: {films['Год производства']}"
                         f"\nЖанр: {films['Жанр']}"
                         f"\nВозрастной рейтинг: {films['Возрастной рейтинг']}"
                         f"\nОписание: {films['Описание']}")

                if len(text) > 1024:
                    text = text[:1021] + '...'
                poster = films['Постер']
                bot.send_photo(message.chat.id, poster, caption=text)

                requests_date = str(datetime.date.today())
                if message.from_user.id not in history_dictionary:
                    history_dictionary[message.from_user.id] = {}

                if requests_date not in history_dictionary[message.from_user.id]:
                    history_dictionary[message.from_user.id][requests_date] = [
                        {
                            'Название': films['Название'],
                            'Рейтинг': films['Рейтинг'],
                            'Год производства': films['Год производства'],
                            'Жанр': films['Жанр'],
                            'Возрастной рейтинг': films['Возрастной рейтинг'],
                            'Описание': films['Описание'],
                            'poster': poster
                        }
                    ]
                else:
                    history_dictionary[message.from_user.id][requests_date].append({
                        'Название': films['Название'],
                        'Рейтинг': films['Рейтинг'],
                        'Год производства': films['Год производства'],
                        'Жанр': films['Жанр'],
                        'Возрастной рейтинг': films['Возрастной рейтинг'],
                        'Описание': films['Описание'],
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
                                        'Название': films['Название'],
                                        'Рейтинг': films['Рейтинг'],
                                        'Год производства': films['Год производства'],
                                        'Жанр': films['Жанр'],
                                        'Возрастной рейтинг': films['Возрастной рейтинг'],
                                        'Описание': films['Описание'],
                                        'poster': poster
                                    }
                                ]
                            else:
                                data[str(message.from_user.id)][requests_date].append({
                                    'Название': films['Название'],
                                    'Рейтинг': films['Рейтинг'],
                                    'Год производства': films['Год производства'],
                                    'Жанр': films['Жанр'],
                                    'Возрастной рейтинг': films['Возрастной рейтинг'],
                                    'Описание': films['Описание'],
                                    'poster': poster
                                })
                    # Перезаписываем файл с обновлёнными данными
                    with open('history_search.json', 'w', encoding='utf-8') as file:
                        json.dump(data, file, ensure_ascii=False, indent=4)

        else:
            bot.send_message(message.from_user.id, f"По вашему запросу ничего не найдено."
                                                       f"\nЧтобы начать заново введите команду /start")
