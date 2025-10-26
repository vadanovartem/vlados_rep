# #1 задание
# import json
#
# def json_print():
#     try:
#         with open("my_json.json", "r", encoding="utf-8") as f:
#             data = json.load(f)
#     except FileNotFoundError:
#         data = None
#     except json.JSONDecodeError:
#         data = {}
#
#     return data
#
# def add(*, text):
#     try:
#         with open("my_json.json", "r", encoding="utf-8") as f:
#             data = json.load(f)
#     except FileNotFoundError:
#         data = {}
#     except json.JSONDecodeError:
#         data = {}
#
#     split_text = text.split(" ")
#     data[split_text[0]] = split_text[1]
#
#     with open("my_json.json", "w", encoding="utf-8") as f:
#         json.dump(data, f, indent=4, ensure_ascii=False)
#
#     return data
#
# def edit():
#     try:
#         with open("my_json.json", "r", encoding="utf-8") as f:
#             data = json.load(f)
#     except FileNotFoundError:
#         print("Ну пиздец")
#
#     user_key = str(input("Введите ключ, значение которого меняем: "))
#     user_value = str(input("Введите ключ, значение которого меняем: "))
#     for key, value in data.items():
#         if key == user_key:
#             data[key] = user_value
#     print("Значение обновлено")
#
#     with open("my_json.json", "w", encoding="utf-8") as f:
#         json.dump(data, f, indent=4, ensure_ascii=False)
#
#     return data
#
# def delete():
#     try:
#         with open("my_json.json", "r", encoding="utf-8") as f:
#             data = json.load(f)
#     except FileNotFoundError:
#         print("Ну пиздец")
#
#     user_key = str(input("Введите ключ, который мы удаляем нахуй (вместе со значением): "))
#
#     for key, value in data.items():
#         if key == user_key:
#             del data[key]
#     print("Удаление завершено")
#
#     with open("my_json.json", "w", encoding="utf-8") as f:
#         json.dump(data, f, indent=4, ensure_ascii=False)
#
#     return data
#
# while True:
#     print("Меню \n1. Посмотреть словарь \n2. Добавить значение \n3. Именить значение \n4. Удалить значение \n5. Мне похуй нахуй")
#     choose = int(input("Введите номер выбора: "))
#     if choose == 1: print(json_print())
#     if choose == 2:
#         text = input("Введите ключ значение через пробел: ")
#         print(add(text = text))
#     if choose == 3: print(edit())
#     if choose == 4: print(delete())
#     if choose == 5:
#         print("Ну и иди нахуй")
#         break

#2 задача

# import logging
#
# file_handler = logging.FileHandler('file.log', mode='a', encoding='utf-8')
# console_handler = logging.StreamHandler()
#
# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(filename)s - %(levelname)s - %(message)s',
#     handlers=[file_handler, console_handler]
# )
#
# logging.info('Программа работает успешно')
# logging.error('Программа пошла по пизде')
# logging.warning("Внимание! Обнаружена странная активность.")
# logging.critical("Тоби пизда")