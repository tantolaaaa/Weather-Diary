import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime
import os


class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary")
        self.root.geometry("800x600")
        self.records = []

        # Интерфейс
        self.create_widgets()

    def create_widgets(self):
        # Поля ввода
        ttk.Label(self.root, text="Дата (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5)
        self.date_entry = ttk.Entry(self.root)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.root, text="Температура (°C):").grid(row=1, column=0, padx=5, pady=5)
        self.temp_entry = ttk.Entry(self.root)
        self.temp_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self.root, text="Описание погоды:").grid(row=2, column=0, padx=5, pady=5)
        self.desc_entry = ttk.Entry(self.root)
        self.desc_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(self.root, text="Осадки (да/нет):").grid(row=3, column=0, padx=5, pady=5)
        self.precipitation_var = tk.StringVar()
        ttk.Radiobutton(self.root, text="Да", variable=self.precipitation_var, value="да").grid(row=3, column=1, padx=5, pady=5, sticky='w')
        ttk.Radiobutton(self.root, text="Нет", variable=self.precipitation_var, value="нет").grid(row=3, column=1, padx=5, pady=5, sticky='e')

        # Кнопка добавления записи
        ttk.Button(self.root, text="Добавить запись", command=self.add_record).grid(row=4, column=0, columnspan=2, pady=10)

        # Таблица для отображения записей
        self.tree = ttk.Treeview(self.root, columns=("Дата", "Температура", "Описание", "Осадки"), show="headings")
        self.tree.column("Дата", width=120)
        self.tree.column("Температура", width=80)
        self.tree.column("Описание", width=300)
        self.tree.column("Осадки", width=80)
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Температура", text="Температура")
        self.tree.heading("Описание", text="Описание")
        self.tree.heading("Осадки", text="Осадки")
        self.tree.grid(row=5, column=0, columnspan=4, sticky='nsew', padx=5, pady=5)

        # Фильтрация
        ttk.Label(self.root, text="Фильтрация по дате:").grid(row=6, column=0, padx=5, pady=5)
        self.filter_date_entry = ttk.Entry(self.root)
        self.filter_date_entry.grid(row=6, column=1, padx=5, pady=5)
        ttk.Button(self.root, text="Фильтровать по дате", command=self.filter_by_date).grid(row=6, column=2, padx=5, pady=5)

        ttk.Label(self.root, text="Фильтрация по температуре (>°C):").grid(row=6, column=3, padx=5, pady=5)
        self.filter_temp_entry = ttk.Entry(self.root)
        self.filter_temp_entry.grid(row=6, column=4, padx=5, pady=5)
        ttk.Button(self.root, text="Фильтровать по температуре", command=self.filter_by_temp).grid(row=6, column=5, padx=5, pady=5)

        # Кнопки сохранения/загрузки
        ttk.Button(self.root, text="Сохранить в JSON", command=self.save_to_json).grid(row=7, column=0, padx=5, pady=5)
        ttk.Button(self.root, text="Загрузить из JSON", command=self.load_from_json).grid(row=7, column=1, padx=5, pady=5)

    def add_record(self):
        date = self.date_entry.get()
        temp = self.temp_entry.get()
        desc = self.desc_entry.get()
        precipitation = self.precipitation_var.get()

        # Проверка корректности ввода
        if not self.is_valid_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты (YYYY-MM-DD)")
            return
        if not temp.lstrip('-').isdigit():
            messagebox.showerror("Ошибка", "Температура должна быть числом")
            return
        if not desc:
            messagebox.showerror("Ошибка", "Описание не должно быть пустым")
            return

        record = {
            "date": date,
            "temperature": int(temp),
            "description": desc,
            "precipitation": precipitation
        }
        self.records.append(record)
        self.update_table()
        messagebox.showinfo("Успех", "Запись добавлена!")

    def filter_by_date(self):
        filter_date = self.filter_date_entry.get()
        filtered_records = [r for r in self.records if r["date"] == filter_date]
        self.update_table(filtered_records)

    def filter_by_temp(self):
        try:
            temp_threshold = int(self.filter_temp_entry.get())
            filtered_records = [r for r in self.records if r["temperature"] > temp_threshold]
            self.update_table(filtered_records)
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число для температуры")

    def update_table(self, records=None):
        self.tree.delete(*self.tree.get_children())
        records = records or self.records
        for record in records:
            self.tree.insert("", "end", values=(record["date"], record["temperature"], record["description"], record["precipitation"]))

    def save_to_json(self):
        with open("weather_diary.json", "w", encoding="utf-8") as f:
            json.dump(self.records, f, ensure_ascii=False, indent=4)
        messagebox.showinfo("Успех", "Данные сохранены в weather_diary.json")

    def load_from_json(self):
        try:
            with open("weather_diary.json", "r", encoding="utf-8") as f:
                self.records = json.load(f)
            self.update_table()
            messagebox.showinfo("Успех", "Данные загружены из weather_diary.json")
        except FileNotFoundError:
            messagebox.showerror("Ошибка", "Файл weather_diary.json не найден")
        except json.JSONDecodeError:
            messagebox.showerror("Ошибка", "Неверный формат JSON-файла")

    def is_valid_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False


if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()