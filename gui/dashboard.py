import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk
from gui import diary_window, forecast_window
from src.api_client import ReqToAPI
from src.city_repository import CityRepo
from src.models import City, WeatherAPI


def weather_icon(code: int) -> str:
    # коды погоды
    if code == 0:
        return "☀ Ясно"
    if code in (1, 2):
        return "⛅ Переменная облачность"
    if code == 3:
        return "☁ Пасмурно"
    if code in (45, 48):
        return "≋ Туман"
    if 51 <= code <= 57:
        return "☂ Морось"
    if 61 <= code <= 67 or 80 <= code <= 82:
        return "☂ Дождь"
    if 71 <= code <= 77 or code in (85, 86):
        return "❄ Снег"
    if code in (95, 96, 99):
        return "⚡ Гроза"
    return "—"


class Dashboard:
    # главное окно
    def __init__(self, root):

        self.root = root
        root.title("МетеоДашборд")
        root.minsize(760, 320)

        self.api = ReqToAPI()
        self.repo = CityRepo(Path(__file__).resolve().parents[1] / "data" / "cities.json")
        self.pool = ThreadPoolExecutor(max_workers=4)
        self.pending = {}
        self.status_text = "Последнее обновление: —"
        self.weather: dict[str, WeatherAPI] = {}
        root.protocol("WM_DELETE_WINDOW", self.close)

        frame = ttk.Frame(root, padding=10)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        controls = ttk.Frame(frame)
        controls.grid(row=0, column=0, sticky="w", pady=(0, 10))
        self.add = ttk.Button(controls, text="Добавить город", command=self.add_city)
        self.remove = ttk.Button(controls, text="Удалить", command=self.remove_city)
        self.refresh = ttk.Button(controls, text="Обновить все", command=self.refresh_all)
        for button in (self.add, self.remove, self.refresh):
            button.pack(side="left", padx=(0, 6))

        columns = ("Город", "Температура, °C", "Влажность, %", "Ветер, км/ч", "Погода")
        self.table = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse", height=14)
        for column, width in zip(columns, (180, 145, 130, 120, 220)):
            self.table.heading(column, text=column)
            self.table.column(column, width=width, anchor="center")
        self.table.grid(row=1, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(frame, command=self.table.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scroll.set)
        self.table.bind("<<TreeviewSelect>>", self.update_buttons)

        bottom = ttk.Frame(frame)
        bottom.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        self.forecast = ttk.Button(bottom, text="Прогноз на 7 дней", command=self.open_forecast)
        self.forecast.pack(side="left")
        self.diary = ttk.Button(bottom, text="Дневник наблюдений", command=self.open_diary)
        self.diary.pack(side="left", padx=6)
        self.status = ttk.Label(bottom, text=self.status_text)
        self.status.pack(side="right")

        try:
            self.repo.load()
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Загрузка городов", str(error), parent=root)
            root.destroy()
            return
        for city in self.repo.cities:
            self.insert_city(city)
        self.refresh_all()

    def update_buttons(self, event=None):
        selected = self.table.selection()
        busy = bool(self.pending)
        text = self.status_text
        if busy:
            text = "Поиск города…" if "search" in self.pending else "Обновление погоды…"
        self.status.configure(text=text)
        self.add.configure(state="disabled" if busy else "normal")
        self.remove.configure(state="normal" if selected and not busy else "disabled")
        self.refresh.configure(state="normal" if self.repo.cities and not busy else "disabled")
        ready = selected and selected[0] in self.weather and hasattr(forecast_window, "ForecastWindow")
        self.forecast.configure(state="normal" if ready else "disabled")
        self.diary.configure(state="normal" if hasattr(diary_window, "DiaryWindow") else "disabled")

    def insert_city(self, city: City) -> str:
        return self.table.insert("", "end", values=(city.name, "—", "—", "—", "—"))

    def add_city(self):
        name = simpledialog.askstring("Добавить город", "Название города", parent=self.root)
        if name is None:
            return
        name = name.strip()
        if not re.fullmatch(r"[^\W\d_][\w .’'-]*", name):
            messagebox.showerror("Название города", "Проверьте название города.", parent=self.root)
            return
        self.pending["search"] = self.pool.submit(self.api.search_city, name)
        self.update_buttons()
        self.root.after(100, self.check_results)

    def remove_city(self):
        row = self.table.selection()[0]
        city = self.repo.cities[self.table.index(row)]
        if not messagebox.askyesno("Удалить город", f"Удалить «{city.name}»?", parent=self.root):
            return
        try:
            self.repo.remove(city)
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Удаление города", str(error), parent=self.root)
            return
        self.table.delete(row)
        self.weather.pop(row, None)
        self.update_buttons()

    def refresh_all(self):
        for row, city in zip(self.table.get_children(), self.repo.cities):
            self.pending[row] = self.pool.submit(self.api.get_weather, city)
        self.update_buttons()
        if self.pending:
            self.root.after(100, self.check_results)

    def check_results(self):
        for row, task in list(self.pending.items()):
            if not task.done():
                continue
            del self.pending[row]
            try:
                result = task.result()
                if row == "search":
                    self.repo.add(result)
                    row = self.insert_city(result)
                    self.table.selection_set(row)
                    self.table.see(row)
                    self.pending[row] = self.pool.submit(self.api.get_weather, result)
                else:
                    self.show_weather(row, result)
            except (ValueError, RuntimeError) as error:
                if row == "search":
                    messagebox.showerror("Добавление города", str(error), parent=self.root)
                else:
                    name = self.table.item(row, "values")[0]
                    self.table.item(row, values=(name, "—", "—", "—", str(error)))
                    self.weather.pop(row, None)
        self.update_buttons()
        if self.pending:
            self.root.after(100, self.check_results)

    def show_weather(self, row: str, weather: WeatherAPI):
        self.weather[row] = weather
        current = weather.current
        name = self.table.item(row, "values")[0]
        self.table.item(row, values=(name, current.temperature_2m, current.relative_humidity_2m,
                                     current.wind_speed_10m, weather_icon(current.weather_code)))
        self.status_text = f"Последнее обновление: {datetime.now():%H:%M:%S}"

    def open_forecast(self):
        row = self.table.selection()[0]
        city = self.repo.cities[self.table.index(row)]
        forecast_window.ForecastWindow(self.root, city, self.weather[row].daily)

    def open_diary(self):
        diary_window.DiaryWindow(self.root, self.repo.cities)

    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()
