

import threading
from socket import *
from customtkinter import *
from random import choice


adjectives = [
    "Швидкий", "Темний", "Легкий", "Сильний",
    "Вогняний", "Холодний", "Яскравий", "Мудрий",
    "Добрий", "Глибокий", "Кольоровий", "Тихий"
]

nouns = [
    "Кіт", "Лис", "Вовк", "Дракон",
    "Орёл", "Тигр", "Панда", "Робот",
    "Хакер", "Космонавт"
]


class MainWindow(CTk):
    def __init__(self):
        super().__init__()

        self.geometry('450x350')
        self.title('LogiTalk')

        self.username = choice(adjectives) + choice(nouns)

        self.sock = socket(AF_INET, SOCK_STREAM)

        try:
            self.sock.connect(('localhost', 8080))
            print('Подключение к серверу успешно!')
        except:
            print('Нет подключения к серверу!')
            self.sock.close()
            self.sock = None

        # Заголовок
        self.title_label = CTkLabel(
            self,
            text='LogiTalk',
            font=('Arial', 22)
        )
        self.title_label.pack(pady=10)

        # Имя пользователя
        self.name_label = CTkLabel(
            self,
            text='Ваш ник: ' + self.username
        )
        self.name_label.pack()

        # Чат
        self.chat = CTkTextbox(
            self,
            width=400,
            height=200
        )
        self.chat.pack(pady=10)

        self.chat.configure(state='disabled')

        # Поле ввода
        self.message_entry = CTkEntry(
            self,
            width=300,
            placeholder_text='Введите сообщение...'
        )
        self.message_entry.pack(pady=5)

        # Отправка по Enter
        self.message_entry.bind(
            '<Return>',
            self.enter_send
        )

        # Кнопка отправки
        self.send_button = CTkButton(
            self,
            text='Надіслати',
            command=self.send_message
        )
        self.send_button.pack(pady=5)

        # Получение сообщений
        if self.sock:
            thread = threading.Thread(
                target=self.receive_message,
                daemon=True
            )
            thread.start()

    def enter_send(self, event):
        self.send_message()
        return 'break'

    def send_message(self):
        message = self.message_entry.get()

        if message and self.sock:
            full_message = (
                f'TEXT@{self.username}@{message}\n'
            )

            try:
                self.sock.sendall(
                    full_message.encode('utf-8')
                )

                self.show_message(
                    self.username,
                    message
                )

                self.message_entry.delete(0, 'end')

            except:
                self.show_message(
                    'LogiTalk',
                    'Ошибка отправки сообщения!'
                )

    def receive_message(self):
        buffer = ''

        while True:
            try:
                data = self.sock.recv(4096).decode('utf-8')

                if not data:
                    break

                buffer += data

                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)

                    if line:
                        self.after(
                            0,
                            self.handle_message,
                            line
                        )

            except:
                break

    def handle_message(self, line):
        parts = line.split('@', 2)

        if len(parts) == 3:
            message_type = parts[0]
            username = parts[1]
            message = parts[2]

            if message_type == 'TEXT':
                self.show_message(username, message)

    def show_message(self, username, message):
        self.chat.configure(state='normal')

        self.chat.insert(
            'end',
            f'{username}: {message}\n'
        )

        self.chat.see('end')
        self.chat.configure(state='disabled')


app = MainWindow()
app.mainloop()
