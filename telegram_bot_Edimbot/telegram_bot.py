import telebot
from telebot import types
import re
import gc
import local_data as pb
import matrix_bot as mb
import token_file as t

bot = telebot.TeleBot(t.token)

user_last_phrase = {}
user_used_recipes = {}
user_recipe_queue = {}

@bot.message_handler(commands=['start'])
def start_message(message):
    bot.send_message(message.from_user.id,
                     f'👋 Добрый день, {message.from_user.first_name}. Вы находитесь в чат-боте EdimBot.\n'
                     '✔ введите список продуктов, через запятую.\n'
                     '✔ в любой момент вы можете перезапустить программу, набрав команду /start.')


@bot.message_handler(func=lambda message: True)
def get_text_messages(message):
    user_id = message.from_user.id
    request = message.text

    words = re.split('\W', request)
    phrase = ''
    for word in words:
        if word:
            word = pb.morph.parse(word)[0].normal_form
            phrase += word + ' '

    phrase = phrase.strip()

    user_last_phrase[user_id] = phrase

    # получаем ТОП рецептов
    recipe_list = mb.get_top_recipes(phrase, top_n=5)

    if not recipe_list:
        bot.send_message(message.chat.id, "😕 Не удалось найти рецепты")
        return

    user_recipe_queue[user_id] = recipe_list

    reply_id = recipe_list.pop(0)

    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton(
        text="🍽 Ещё рецепт",
        callback_data="more_recipe"
    ))

    bot.send_message(
        message.chat.id,
        pb.answer[reply_id],
        reply_markup=keyboard
    )

@bot.callback_query_handler(func=lambda call: call.data == "more_recipe")
def more_recipe(call):
    user_id = call.from_user.id

    if user_id not in user_recipe_queue or not user_recipe_queue[user_id]:
        bot.answer_callback_query(call.id, "Больше вариантов нет 🙂")
        return

    reply_id = user_recipe_queue[user_id].pop(0)

    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton(
        text="🍽 Ещё рецепт",
        callback_data="more_recipe"
    ))

    bot.send_message(
        call.message.chat.id,
        pb.answer[reply_id],
        reply_markup=keyboard
    )

    bot.answer_callback_query(call.id)
gc.collect()
bot.infinity_polling(none_stop=True)


# отработка в консоле
# print("Пишите ваш вопрос, слова exit или выход для выхода: ")
# request=""
# while request not in ['exit', 'выход']:
#     request=input()
#     words= re.split('\W',request)
#     print(words)
#     phrase=""
#     for word in words:
#         print(word)
#         word = morph.parse(word)[0].normal_form
#         phrase = phrase + word + " "
#         print(phrase)
#     reply_id = int(pipe_q.predict([phrase.strip()]))
#     print(reply_id)
#     print(answer[reply_id])
