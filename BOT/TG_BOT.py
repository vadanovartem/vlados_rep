import json
from datetime import datetime
from config import TOKEN
import telebot
from telebot import types

bot = telebot.TeleBot(TOKEN)
tasks = {}
temp_tasks = {}

def load_tasks():
    try:
        with open('tasks.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            return {int(k): v for k, v in data.items()}
    except FileNotFoundError:
        return {}


def save_tasks():
    with open('tasks.json', 'w', encoding='utf-8') as f:
        json.dump(tasks, f, ensure_ascii=False, indent=4)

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
    bot.clear_step_handler_by_chat_id(message.chat.id)
    markup = types.InlineKeyboardMarkup()

    btn1 = types.InlineKeyboardButton('Инфо', callback_data='info')
    btn2 = types.InlineKeyboardButton('МЕНЮ', callback_data='menu')

    markup.add(btn1, btn2)

    bot.send_message(message.chat.id, 'Добро пожаловать в твой личный планировщик задач!', reply_markup=markup)

def info(chat_id):
    bot.clear_step_handler_by_chat_id(chat_id)
    markup = types.InlineKeyboardMarkup()
    btn_back = types.InlineKeyboardButton('🏠 Назад', callback_data='back_to_start')
    markup.add(btn_back)

    bot.send_message(chat_id, "Это тестовый бот для управления задачами.", reply_markup=markup)

def menu(chat_id):
    bot.clear_step_handler_by_chat_id(chat_id)
    markup = types.InlineKeyboardMarkup()

    btn1 = types.InlineKeyboardButton('+ Добавить задачу', callback_data='add')
    btn2 = types.InlineKeyboardButton('- Удалить задачу', callback_data='remove')
    btn3 = types.InlineKeyboardButton('📋 Посмотреть задачи', callback_data='show')

    markup.add(btn1, btn2)
    markup.add(btn3)

    bot.send_message(chat_id, "📌 МЕНЮ:", reply_markup=markup)


def add_to_planner(message):

    markup = types.InlineKeyboardMarkup()
    btn_back = types.InlineKeyboardButton('🏠 Назад в меню', callback_data='menu')
    markup.add(btn_back)

    bot.send_message(message.chat.id, "Название события: ", reply_markup=markup)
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

        if deadline_obj < datetime.now():
            bot.send_message(message.chat.id, "Введите дату в будущем, а не в прошлом!")
            bot.register_next_step_handler(message, get_deadline, title, description)
            return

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
        bot.send_message(message.chat.id, "❌ Неверный формат даты! Введите правильную дату (например 25.10.2025 18:00)")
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

    save_tasks()

def show_task_start(message):
    titles = []

    markup = types.InlineKeyboardMarkup()
    btn_back = types.InlineKeyboardButton('🏠 Назад в меню', callback_data='menu')
    markup.add(btn_back)

    for task_id, task in tasks.items():
        titles.append(task['title'])
    if not tasks:
        bot.send_message(message.chat.id, "У вас ещё нет событий")
        menu(message.chat.id)
    else:
        bot.send_message(message.chat.id, f"Введите название события: {titles}", reply_markup=markup)
        bot.register_next_step_handler(message, process_task_id, action='show')


def remove_task_start(message):
    titles = []

    markup = types.InlineKeyboardMarkup()
    btn_back = types.InlineKeyboardButton('🏠 Назад в меню', callback_data='menu')
    markup.add(btn_back)

    for task_id, task in tasks.items():
        titles.append(task['title'])

    if not tasks:
        bot.send_message(message.chat.id, "У вас ещё нет событий")
        menu(message.chat.id)
        return

    bot.send_message(message.chat.id, f"Введите название события для удаления: {titles}", reply_markup=markup)
    bot.register_next_step_handler(message, process_task_id, action='remove')


def process_task_id(message, action):
    try:
        user_input = message.text.strip()

        found_id = None
        for task_id, task in tasks.items():
            if task['title'].lower() == user_input.lower():
                found_id = task_id
                break

        if found_id is None:
            bot.send_message(message.chat.id, "❌ Задачи с таким названием не существует!")
            menu(message.chat.id)
            return

        if action == 'show':
            show_task(message, found_id)
        elif action == 'remove':
            remove_task(message, found_id)

    except ValueError:
        bot.send_message(message.chat.id, "❌ Введите корректный номер!")
        menu(message.chat.id)

def show_task(message, found_id):
    deadline = tasks[found_id]['deadline']
    deadline_obj = datetime.strptime(deadline, "%d.%m.%Y %H:%M")
    message_text = f"""
            📝 Задача #{found_id}

            Название: {tasks[found_id]['title']}
            Описание: {tasks[found_id]['description']}
            Дедлайн: {deadline_obj}
            Приоритет: {tasks[found_id]['priority']}
            """

    bot.send_message(message.chat.id, f"Инфо по заданию {found_id}")
    bot.send_message(message.chat.id, message_text)
    menu(message.chat.id)

def remove_task(message, found_id):
    bot.send_message(message.chat.id, f"Задача {tasks[found_id]['title']} - удалена успешно")
    tasks.pop(found_id)
    save_tasks()
    menu(message.chat.id)


if __name__ == '__main__':
    tasks = load_tasks()
    print('Бот запущен!')
    bot.infinity_polling()