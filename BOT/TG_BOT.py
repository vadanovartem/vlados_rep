from datetime import datetime
from config import TOKEN
import telebot
from telebot import types

bot = telebot.TeleBot(TOKEN)
tasks = {}
temp_tasks = {}

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    chat_id = call.message.chat.id
    priority = None

    if call.data == 'info':
        info(chat_id)
    elif call.data == 'menu':
        menu(chat_id)
    elif call.data == 'back_to_start':
        send_welcome(call.message)
    elif call.data == 'add':
        add_to_planner(call.message)
    elif call.data == 'remove':
        remove_task_start(call.message)
    elif call.data == 'show':
        show_task_start(call.message)

    elif call.data == 'priority_low':
        priority = "Низкий 🟢"
    elif call.data == 'priority_mid':
        priority = "Средний 🟡"
    elif call.data == 'priority_high':
        priority = "Высокий 🔴"

    user_id = call.from_user.id
    if priority and user_id in temp_tasks:
        temp_tasks[user_id]['priority'] = priority
        task_data = temp_tasks[user_id]

        add_task(
            task_data['title'],
            task_data['description'],
            task_data['deadline'],
            task_data['priority']
        )

        del temp_tasks[user_id]
        bot.send_message(chat_id, f"✅ Задача '{task_data['title']}' добавлена!")
        menu(chat_id)

    bot.answer_callback_query(call.id)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.InlineKeyboardMarkup()

    btn1 = types.InlineKeyboardButton('Инфо', callback_data='info')
    btn2 = types.InlineKeyboardButton('МЕНЮ', callback_data='menu')

    markup.add(btn1, btn2)

    bot.send_message(message.chat.id, 'Добро пожаловать в твой личный планировщик задач!', reply_markup=markup)

def info(chat_id):
    markup = types.InlineKeyboardMarkup()
    btn_back = types.InlineKeyboardButton('🏠 Назад', callback_data='back_to_start')
    markup.add(btn_back)

    bot.send_message(chat_id, "Это тестовый бот для управления задачами.", reply_markup=markup)

def menu(chat_id):
    markup = types.InlineKeyboardMarkup()

    btn1 = types.InlineKeyboardButton('+ Добавить задачу', callback_data='add')
    btn2 = types.InlineKeyboardButton('- Удалить задачу', callback_data='remove')
    btn3 = types.InlineKeyboardButton('📋 Посмотреть задачи', callback_data='show')

    markup.add(btn1, btn2)
    markup.add(btn3)

    bot.send_message(chat_id, "📌 МЕНЮ:", reply_markup=markup)


def add_to_planner(message):
    bot.send_message(message.chat.id, "Название события: ")
    bot.register_next_step_handler(message, get_name)

def get_name(message):
    title = message.text
    bot.send_message(message.chat.id, "Описание события: ")
    bot.register_next_step_handler(message, get_description, title)

def get_description(message, title):
    description = message.text
    bot.send_message(message.chat.id, "Введите дедлайн события (строго в формате 01.01.2025 00:00): ")
    bot.register_next_step_handler(message, get_deadline, title, description)

def get_deadline(message, title, description):
    deadline = message.text
    user_id = message.from_user.id


    try:
        deadline_obj = datetime.strptime(deadline, "%d.%m.%Y %H:%M")

        markup = types.InlineKeyboardMarkup()
        btn1 = types.InlineKeyboardButton('Низкий 🟢', callback_data='priority_low')
        btn2 = types.InlineKeyboardButton('Средний 🟡', callback_data='priority_mid')
        btn3 = types.InlineKeyboardButton('Высокий 🔴', callback_data='priority_high')
        markup.add(btn1, btn2, btn3)

        bot.send_message(message.chat.id, "🎯 Выберите приоритет задачи:", reply_markup=markup)
        temp_tasks[user_id] = {
            'title': title,
            'description': description,
            'deadline': deadline_obj.isoformat(),
        }

    except ValueError:
        bot.send_message(message.chat.id, "❌ Неверный формат даты! Пример: 25.10.2025 18:00")
        bot.register_next_step_handler(message, get_deadline, title, description)


def add_task(title, description, deadline, priority):
    if not tasks:
        task_id = 1
    else:
        task_id = max(tasks.keys()) + 1

    tasks[task_id] = {
        'title': title,
        'description': description,
        'deadline': deadline,
        'priority': priority
    }

def show_task_start(message):
    titles = []
    for tasks.items in tasks:
        titles.append(tasks.items['title'])
    if not tasks:
        bot.send_message(message.chat.id, "У вас ещё нет событий")
        menu(message.chat.id)
    else:
        bot.send_message(message.chat.id, f"Введите название события: {titles}")
        bot.register_next_step_handler(message, process_task_id, action='show')


def remove_task_start(message):
    if not tasks:
        bot.send_message(message.chat.id, "У вас ещё нет событий")
        menu(message.chat.id)
        return

    number = list(tasks.keys())
    bot.send_message(message.chat.id, f"Введите ID задачи для удаления: {number}")
    bot.register_next_step_handler(message, process_task_id, action='remove')


def process_task_id(message, action):
    try:
        num = int(message.text)

        if num not in tasks:
            bot.send_message(message.chat.id, "❌ Задачи с таким ID не существует!")
            menu(message.chat.id)
            return

        if action == 'show':
            show_task(message, num)
        elif action == 'remove':
            remove_task(message, num)

    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите корректный номер!")
        menu(message.chat.id)

def show_task(message, num):
    deadline = tasks[num]['deadline']
    deadline_obj = datetime.strptime(deadline, "%Y-%m-%dT%H:%M:%S")
    message_text = f"""
            📝 Задача #{num}

            Название: {tasks[num]['title']}
            Описание: {tasks[num]['description']}
            Дедлайн: {deadline_obj}
            Приоритет: {tasks[num]['priority']}
            """

    bot.send_message(message.chat.id, f"Инфо по заданию {num}")
    bot.send_message(message.chat.id, message_text)
    menu(message.chat.id)

def remove_task(message, num):
    bot.send_message(message.chat.id, f"Задача {tasks[num]['title']} - удалена успешно")
    tasks.pop(num)
    menu(message.chat.id)


if __name__ == '__main__':
    print('Бот запущен!')
    bot.infinity_polling()