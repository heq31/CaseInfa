import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path
from src.models import DiaryEntry
from src.diary_repository import DiaryRepository
from src.validators import validate_date, validate_temperature


class DiaryWindow(tk.Toplevel):
    def __init__(self, parent, cities):
        super().__init__(parent)

        self.title("Дневник наблюдений")
        self.geometry("900x600")

        self.cities = cities

        path = Path(__file__).resolve().parents[1] / "data" / "diary.json"
        self.diary = DiaryRepository(path)
        try:
            self.diary.load()
        except (ValueError, RuntimeError, OSError) as error:
            messagebox.showerror("Ошибка", str(error), parent=self)
            self.destroy()
            return


        form = ttk.LabelFrame(self, text="Добавить наблюдение")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Дата (ДД.ММ.ГГГГ)").grid(row=0, column=0, padx=5, pady=5)

        self.date_entry = ttk.Entry(form)
        self.date_entry.grid(row=1, column=0, padx=5, pady=5)

        ttk.Label(form, text="Город").grid(row=0, column=1, padx=5, pady=5)

        city_names = []

        for city in self.cities:
            city_names.append(city.name)

        self.city_box = ttk.Combobox(form, values=city_names, state="readonly")
        self.city_box.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form, text="Температура (°C)").grid(row=0, column=2, padx=5, pady=5)

        self.temp_entry = ttk.Entry(form)
        self.temp_entry.grid(row=1, column=2, padx=5, pady=5)

        ttk.Label(form, text="Заметка").grid(row=0, column=3, padx=5, pady=5)

        self.note_text = tk.Text(form, width=25, height=3)
        self.note_text.grid(row=1, column=3, padx=5, pady=5)

        self.save_button = ttk.Button(form, text="Сохранить",
                                      command=self.save_entry)
        self.save_button.grid(row=1, column=4, padx=10, pady=5)

        filters = ttk.LabelFrame(self, text="Фильтры")
        filters.pack(fill="x", padx=10, pady=5)

        ttk.Label(filters, text="Город").grid(row=0, column=0, padx=5)

        self.filter_city = ttk.Combobox(
            filters, values=["Все города"] + city_names, state="readonly"
        )
        self.filter_city.grid(row=0, column=1, padx=5, pady=10)
        self.filter_city.current(0)

        ttk.Label(filters, text="С").grid(row=0, column=2, padx=5)

        self.start_entry = ttk.Entry(filters, width=15)
        self.start_entry.grid(row=0, column=3, padx=5)

        ttk.Label(filters, text="По").grid(row=0, column=4, padx=5)

        self.end_entry = ttk.Entry(filters, width=15)
        self.end_entry.grid(row=0, column=5, padx=5)

        ttk.Button(filters, text="Применить",
                   command=self.apply_filters).grid(row=0, column=6, padx=10)

        ttk.Button(filters, text="Сбросить",
                   command=self.reset_filters).grid(row=0, column=7, padx=5)

        columns = ("Дата", "Город", "Температура", "Заметка")
        self.table = ttk.Treeview(self, columns=columns, show="headings", height=7)

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=150, anchor="center")

        self.table.pack(fill="x", padx=10, pady=10)

        graph = ttk.LabelFrame(self, text="Динамика записей по дням")
        graph.pack(fill="both", expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(graph, bg="white", height=160)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Configure>", self.draw_chart)

        self.update_table(self.diary.entries)

    def save_entry(self):
        day = self.date_entry.get()
        city = self.city_box.get()
        temperature = self.temp_entry.get()
        note = self.note_text.get("1.0", "end-1c")

        if not validate_date(day):
            messagebox.showerror("Ошибка", "Некорректная дата", parent=self)
            return

        if not city:
            messagebox.showerror("Ошибка", "Выберите город", parent=self)
            return

        if not validate_temperature(temperature):
            messagebox.showerror("Ошибка", "Некорректная температура", parent=self)
            return

        entry = DiaryEntry(
            day=datetime.strptime(day, "%d.%m.%Y").date(),
            city=city,
            temperature=float(temperature),
            note=note
        )

        self.diary.add_entry(entry)

        try:
            self.diary.save()
        except OSError:
            self.diary.entries.pop()
            messagebox.showerror("Ошибка", "Не удалось сохранить запись", parent=self)
            return

        self.apply_filters()
        messagebox.showinfo("Успех", "Запись сохранена", parent=self)



    def update_table(self, entries):
        for item in self.table.get_children():
            self.table.delete(item)

        for entry in entries:
            self.table.insert("", "end", values=(
                entry.day.strftime("%d.%m.%Y"),
                entry.city,
                entry.temperature,
                entry.note
            ))

        self.chart_entries = entries
        self.draw_chart()

    def apply_filters(self):
        city = self.filter_city.get()
        start = self.start_entry.get()
        end = self.end_entry.get()

        if city == "Все города":
            city = None

        start_date = None
        end_date = None

        if start:
            if not validate_date(start):
                messagebox.showerror("Ошибка", "Неверная начальная дата", parent=self)
                return

            start_date = datetime.strptime(start, "%d.%m.%Y").date()

        if end:
            if not validate_date(end):
                messagebox.showerror("Ошибка", "Неверная конечная дата", parent=self)
                return

            end_date = datetime.strptime(end, "%d.%m.%Y").date()

        if start_date and end_date and start_date > end_date:
            messagebox.showerror("Ошибка", "Начальная дата позже конечной", parent=self)
            return

        result = self.diary.filter_entries(city, start_date, end_date)

        self.update_table(result)

    def reset_filters(self):
        self.filter_city.current(0)
        self.start_entry.delete(0, tk.END)
        self.end_entry.delete(0, tk.END)

        self.update_table(self.diary.entries)

    def draw_chart(self, event=None):
        self.canvas.delete("all")

        counts = {}

        for entry in self.chart_entries:
            day = entry.day

            if day not in counts:
                counts[day] = 0

            counts[day] += 1

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 100 or height < 80:
            return

        if not counts:
            self.canvas.create_text(
                width / 2, height / 2, text="Нет записей"
            )
            return

        days = sorted(counts)
        maximum = max(counts.values())

        step = (width - 60) / len(days)

        for i in range(len(days)):
            day = days[i]
            count = counts[day]

            x = 30 + i * step
            bar_height = (height - 60) * count / maximum

            self.canvas.create_rectangle(
                x + step * 0.2, height - 30 - bar_height,
                x + step * 0.8, height - 30,
                fill="steelblue"
            )

            self.canvas.create_text(
                x + step / 2, height - 40 - bar_height,
                text=str(count)
            )

            self.canvas.create_text(
                x + step / 2, height - 15,
                text=day.strftime("%d.%m")
            )