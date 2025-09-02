import json

import reply_bot.reply
from telebot.types import Message
from reply_bot.reply import gen_marcup
from loader import bot
import os


list_data = []
@bot.message_handler(func=lambda message: message.text == 'Просмотр истории поиска фильмов и сериалов.')
def choise_history(message:Message):
    bot.send_message(message.from_user.id,'Выберите одно из действий ниже',
                     reply_markup=gen_marcup(['Просмотр истории по дате',
                                              'Полный просмотр истории.']))

@bot.message_handler(func=lambda message: message.text == 'Полный просмотр истории.')
def handler_history(message: Message):
    user_id = message.from_user.id
    if not os.path.exists('history_search.json'):
        bot.send_message(message.from_user.id, 'Ваша история поиска пуста.')
    else:
        bot.send_message(message.from_user.id,'Вот ваша история запросов.')
        with open('history_search.json','r',encoding='utf-8') as file:
            data = json.load(file)
            if str(message.from_user.id) in data.keys():
                for i_data, i_info in data.items():
                    if str(i_data) == str(user_id):
                        for i_information, i_names in i_info.items():
                            for i_elem in i_names:
                                text = (f'\n_____{i_information}_____\n'
                                        f'\nНазвание: {i_elem['Название']}'
                                        f'\nРейтинг: {i_elem['Рейтинг']}'
                                        f'\nГод производства: {i_elem['Год производства']}'
                                        f'\nЖанр: {i_elem['Жанр']}'
                                        f'\nОписание: {i_elem['Описание']}'
                                        )
                                if len(text) > 1024:
                                    text = text[:1021] + '...'
                                poster = i_elem['poster']

                                bot.send_photo(message.chat.id, poster, caption=text)
                    else:
                        bot.send_message(message.from_user.id, 'Ваша история запросов пуста.')



@bot.message_handler(func=lambda message: message.text =='Просмотр истории по дате')
def handler_history_by_date(message: Message):
    user_id = str(message.from_user.id)
    list_data.clear()

    if not os.path.exists('history_search.json'):
        bot.send_message(message.from_user.id, 'Ваша история поиска пуста.')
        return

    with open('history_search.json', 'r', encoding='utf-8') as file:
        data = json.load(file)

    if user_id in data:
        user_history = data[user_id]
        list_data.extend(user_history.keys())

        if list_data:
            bot.send_message(
                message.from_user.id,
                'Выберите дату просмотра:',
                reply_markup=gen_marcup(list_data)
            )
        else:
            bot.send_message(message.from_user.id, 'История по дате отсутствует.')
    else:
        bot.send_message(message.from_user.id, 'У вас нет сохраненной истории поиска.')


@bot.message_handler(func=lambda message: message.text in list_data)
def choise_data(message: Message):
    bot.send_message(message.from_user.id, f'Вот ваша история запросов за {message.text}',
                     reply_markup=reply_bot.reply.ReplyKeyboardRemove())
    user_data_choise = str(message.text)

    with open('history_search.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
        user_id_str = str(message.from_user.id)

        if user_id_str in data:
            user_data = data[user_id_str]
            if user_data and user_data.get(user_data_choise):
                for i_elem in user_data[user_data_choise]:
                    text = (f'\n_____{user_data_choise}_____\n'
                            f'\nНазвание: {i_elem["Название"]}'
                            f'\nРейтинг: {i_elem["Рейтинг"]}'
                            f'\nГод производства: {i_elem["Год производства"]}'
                            f'\nЖанр: {i_elem["Жанр"]}'
                            f'\nОписание: {i_elem["Описание"]}')
                    if len(text) > 1024:
                        text = text[:1021] + '...'
                    poster = i_elem['poster']
                    bot.send_photo(message.chat.id, poster, caption=text)
            else:
                bot.send_message(message.chat.id, "Нет данных за выбранную дату.")
        else:
            bot.send_message(message.chat.id, "У вас нет истории запросов за этот период.")