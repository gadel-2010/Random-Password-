import random
import string
import json
import os
from tkinter import *
from tkinter import ttk, messagebox

# ------------------ Файл для сохранения истории ------------------
HISTORY_FILE = "password_history.json"

# ------------------ Функции генерации и работы с историей ------------------
def generate_password(length, use_digits, use_letters, use_symbols):
    """Генерирует случайный пароль на основе заданных параметров"""
    characters = ""
    if use_digits:
        characters += string.digits
    if use_letters:
        characters += string.ascii_letters
    if use_symbols:
        characters += string.punctuation

    if not characters:
        return ""

    password = ''.join(random.choice(characters) for _ in range(length))
    return password

def load_history():
    """Загружает историю из JSON-файла"""
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(history):
    """Сохраняет историю в JSON-файл"""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=4, ensure_ascii=False)

def add_to_history(password, settings):
    """Добавляет пароль в историю"""
    history = load_history()
    history.append({
        "password": password,
        "settings": settings,
        "length": len(password)
    })
    save_history(history)
    return history

# ------------------ GUI приложение ------------------
class PasswordGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Password Generator")
        self.root.geometry("700x500")
        self.root.resizable(True, True)

        # Переменные
        self.pass_length = IntVar(value=12)
        self.use_digits = BooleanVar(value=True)
        self.use_letters = BooleanVar(value=True)
        self.use_symbols = BooleanVar(value=False)

        # История
        self.history = load_history()

        # Создание элементов интерфейса
        self.create_widgets()
        self.update_history_table()

    def create_widgets(self):
        # Рамка настроек
        settings_frame = LabelFrame(self.root, text="Настройки пароля", padx=10, pady=10)
        settings_frame.pack(fill="x", padx=10, pady=5)

        # Ползунок длины пароля
        Label(settings_frame, text="Длина пароля:").grid(row=0, column=0, sticky="w")
        self.length_scale = Scale(settings_frame, from_=4, to=32, orient=HORIZONTAL,
                                  variable=self.pass_length, length=300)
        self.length_scale.grid(row=0, column=1, padx=10, pady=5)
        self.length_label = Label(settings_frame, text="12")
        self.length_label.grid(row=0, column=2)
        self.length_scale.config(command=lambda x: self.length_label.config(text=str(self.pass_length.get())))

        # Чекбоксы
        Checkbutton(settings_frame, text="Цифры (0-9)", variable=self.use_digits).grid(row=1, column=0, sticky="w")
        Checkbutton(settings_frame, text="Буквы (A-Z, a-z)", variable=self.use_letters).grid(row=1, column=1, sticky="w")
        Checkbutton(settings_frame, text="Спецсимволы (!@#$%...)", variable=self.use_symbols).grid(row=1, column=2, sticky="w")

        # Кнопка генерации
        self.gen_button = Button(self.root, text="Сгенерировать пароль", command=self.generate_and_save,
                                 bg="lightblue", font=("Arial", 12))
        self.gen_button.pack(pady=10)

        # Поле для отображения пароля
        self.password_var = StringVar()
        pass_entry = Entry(self.root, textvariable=self.password_var, font=("Courier", 14), width=40, justify="center")
        pass_entry.pack(pady=5)

        # Кнопка копирования
        copy_btn = Button(self.root, text="Копировать в буфер", command=self.copy_to_clipboard)
        copy_btn.pack(pady=5)

        # Таблица истории
        history_frame = LabelFrame(self.root, text="История паролей", padx=5, pady=5)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("#", "Пароль", "Длина", "Настройки")
        self.tree = ttk.Treeview(history_frame, columns=columns, show="headings")
        self.tree.heading("#", text="№")
        self.tree.heading("Пароль", text="Пароль")
        self.tree.heading("Длина", text="Длина")
        self.tree.heading("Настройки", text="Настройки")

        self.tree.column("#", width=40)
        self.tree.column("Пароль", width=250)
        self.tree.column("Длина", width=60)
        self.tree.column("Настройки", width=200)

        scrollbar = Scrollbar(history_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопка очистки истории
        clear_btn = Button(history_frame, text="Очистить историю", command=self.clear_history, fg="red")
        clear_btn.pack(pady=5)

    def generate_and_save(self):
        # Проверка: выбран хотя бы один тип символов
        if not (self.use_digits.get() or self.use_letters.get() or self.use_symbols.get()):
            messagebox.showerror("Ошибка", "Выберите хотя бы один тип символов (цифры, буквы или спецсимволы)!")
            return

        length = self.pass_length.get()
        if length < 4 or length > 32:
            messagebox.showerror("Ошибка", "Длина пароля должна быть от 4 до 32 символов!")
            return

        settings = f"Дл:{length} " + \
                   ("Цифры " if self.use_digits.get() else "") + \
                   ("Буквы " if self.use_letters.get() else "") + \
                   ("Спецсимволы" if self.use_symbols.get() else "")

        password = generate_password(length,
                                     self.use_digits.get(),
                                     self.use_letters.get(),
                                     self.use_symbols.get())

        if password:
            self.password_var.set(password)
            self.history = add_to_history(password, settings)
            self.update_history_table()
        else:
            messagebox.showerror("Ошибка", "Не удалось сгенерировать пароль!")

    def update_history_table(self):
        # Очищаем таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Загружаем свежие данные из файла
        self.history = load_history()

        # Заполняем заново
        for idx, record in enumerate(self.history, start=1):
            self.tree.insert("", "end", values=(idx, record["password"], record["length"], record["settings"]))

    def copy_to_clipboard(self):
        pwd = self.password_var.get()
        if pwd:
            self.root.clipboard_clear()
            self.root.clipboard_append(pwd)
            messagebox.showinfo("Скопировано", "Пароль скопирован в буфер обмена!")
        else:
            messagebox.showwarning("Нет пароля", "Сначала сгенерируйте пароль!")

    def clear_history(self):
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            save_history([])  # Очищаем файл
            self.history = []
            self.update_history_table()
            messagebox.showinfo("Готово", "История очищена!")

# ------------------ Запуск приложения ------------------
if __name__ == "__main__":
    root = Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()
