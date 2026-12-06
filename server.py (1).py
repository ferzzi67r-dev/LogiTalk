

import threading
from socket import *

server = socket(AF_INET, SOCK_STREAM)
server.bind(('localhost', 8080))
server.listen()

clients = []


def send_all(message, sender=None):
    for client in clients[:]:
        if client != sender:
            try:
                client.sendall(message.encode('utf-8'))
            except:
                if client in clients:
                    clients.remove(client)


def bot_answer(message):
    message = message.lower().strip()

    if 'привет' in message or 'hello' in message:
        return 'Привет! Я LogiAI. Рад знакомству!'

    elif 'как дела' in message:
        return 'У меня всё отлично! А у тебя?'

    elif 'как тебя зовут' in message:
        return 'Я LogiAI — искусственный интеллект LogiTalk!'

    elif 'что ты умеешь' in message or 'помощь' in message:
        return 'Я умею общаться, отвечать на вопросы и помогать с программированием.'

    elif 'python' in message:
        return 'Python — отличный язык программирования! Что ты хочешь узнать?'

    elif 'спасибо' in message:
        return 'Пожалуйста! Всегда рад помочь!'

    elif 'пока' in message:
        return 'Пока! До скорой встречи!'

    elif '?' in message:
        return 'Интересный вопрос! Расскажи немного подробнее.'

    else:
        return 'Я пока учусь отвечать на такие сообщения. Попробуй спросить по-другому!'


def handle_client(client):
    while True:
        try:
            data = client.recv(4096).decode('utf-8')

            if not data:
                break

            for line in data.split('\n'):
                if not line:
                    continue

                send_all(line + '\n', client)

                if line.startswith('TEXT@'):
                    parts = line.split('@', 2)

                    if len(parts) == 3:
                        username = parts[1]
                        message = parts[2]

                        if message.startswith('/bot'):
                            question = message[4:].strip()
                            answer = bot_answer(question)

                            bot_message = (
                                f'TEXT@LogiAI@{answer}\n'
                            )

                            send_all(bot_message)

        except:
            break

    if client in clients:
        clients.remove(client)

    client.close()


print('LogiTalk сервер запущен!')

while True:
    client, address = server.accept()
    clients.append(client)

    print('Подключился новый пользователь:', address)

    thread = threading.Thread(
        target=handle_client,
        args=(client,),
        daemon=True
    )
    thread.start()
