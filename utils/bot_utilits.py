from telebot.types import BotCommand
from config.config_python_bot import BOT_COMMANDS


def set_default_commands(bot):
    bot.set_my_commands(
        [BotCommand(*i) for i in BOT_COMMANDS]
    )
