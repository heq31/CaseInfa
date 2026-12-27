import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from src.forecast_service import forecast_rows, save_csv, weather_day_counts
from src.models import City, WeekForecast

BLUE, RED, GREEN = "#2563bf", "#cc4927", "#00796b"


def draw(canvas, rows, rain):
    canvas.delete("all")
    width, height = canvas.winfo_width(), canvas.winfo_height()
    if width < 100 or height < 100:
        return
    step = (width - 56) / 7
    # Для осадков берём один показатель, для температуры — два.
    if rain:
        values = [row[3] for row in rows]
    else:
        values = [row[1] for row in rows] + [row[2] for row in rows]
    bottom, top = min(0, *values), max(0, *values)

    def y(value):
        # Ось Y на экране направлена вниз. Максимум рисуем сверху.
        # Если все значения нулевые, избегаем деления на ноль.
        scale = (height - 76) / (top - bottom or 1)
        return 26 + (top - value) * scale

    for value in sorted({bottom, top, 0}):
        canvas.create_line(42, y(value), width-10, y(value), fill="#ccd6e2")
        canvas.create_text(36, y(value), text=f"{value:g}", anchor="e")
    previous = None
    for i, (day, low, high, mm) in enumerate(rows):
        x = 44 + (i + 0.5) * step
        canvas.create_text(x, height-14, text=day.strftime("%d.%m"))
        if rain:
            point = (x, y(mm))
            if previous:
                canvas.create_line(*previous, *point, fill=GREEN, width=3)
            previous = point
            canvas.create_oval(x-4, y(mm)-4, x+4, y(mm)+4, fill=GREEN, outline="")
            canvas.create_text(x, y(mm)-14, text=f"{mm:g}", fill=GREEN)
        else:
            # Слева от центра дня рисуем минимум, справа — максимум.
            for offset, value, color in [(-1, low, BLUE), (1, high, RED)]:
                edge = x + offset * step * 0.32
                canvas.create_rectangle(x, y(0), edge, y(value),
                                        fill=color, outline=color)
                canvas.create_text((x+edge)/2, y(value) + (11 if value < 0 else -11),
                                   text=f"{value:g}", fill=color)


class ForecastWindow(tk.Toplevel):
    def __init__(self, parent, city: City, week: WeekForecast):
        super().__init__(parent)
        self.title(f"{city.name} • Прогноз на 7 дней")
        self.geometry("1000x620")
        self.minsize(850, 560)
        self.city = city
        try:
            self.rows = forecast_rows(week)
        except ValueError as error:
            self.destroy()
            messagebox.showerror('Прогноз', str(error), parent=parent)
            return
        body = ttk.Frame(self, padding=18)
        body.pack(fill="both", expand=True)
        bar = ttk.Frame(body)
        bar.pack(fill="x")
        ttk.Label(bar, text=f"{city.name}  /  7 дней", font=("Segoe UI", 17, "bold")).pack(side="left")
        self.export = ttk.Button(bar, text="Сохранить в CSV", command=self.save)
        self.export.pack(side="right")
        graphs = ttk.Frame(body)
        graphs.pack(fill="both", expand=True, pady=8)
        self.plots = []
        for rain, title in enumerate(["Температура, °C", "Осадки, мм"]):
            frame = ttk.LabelFrame(graphs, text=title)
            frame.pack(side="left", expand=True, fill="both", padx=3)
            if not rain:
                for name, color in [("■ Минимум", BLUE), ("■ Максимум", RED)]:
                    ttk.Label(frame, text=name, foreground=color).pack(side="bottom")
            plot = tk.Canvas(frame, width=360, height=180, bg="white", highlightthickness=0)
            plot.pack(expand=True, fill="both")
            self.plots.append(plot)
            plot.bind("<Configure>", self.redraw)
        tables = ttk.Frame(body)
        tables.pack(fill="x")
        columns = ("Дата", "Минимум, °C", "Максимум, °C", "Осадки, мм")
        self.table = ttk.Treeview(tables, columns=columns, show="headings", height=7)
        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, anchor="center", width=140)
        self.table.pack(side="left", fill="x", expand=True)
        for day, low, high, mm in self.rows:
            self.table.insert("", "end", values=(day.strftime("%d.%m.%Y"), low, high, mm))

        # Сколько дней из семи приходится на каждый вид погоды
        self.summary = ttk.Treeview(tables, columns=("Погода", "Кол-во дней"),
                                    show="headings", height=7)
        for col, width in [("Погода", 190), ("Кол-во дней", 100)]:
            self.summary.heading(col, text=col)
            self.summary.column(col, anchor="center", width=width)
        self.summary.pack(side="left", fill="y", padx=(10, 0))
        for name, days in weather_day_counts(week.weather_code):
            self.summary.insert("", "end", values=(name, days))

    def redraw(self, event=None):
        for rain, plot in enumerate(self.plots):
            draw(plot, self.rows, rain)

    def save(self):
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")])
        if path:
            try:
                save_csv(path, self.city, self.rows)
                messagebox.showinfo("Экспорт", "Сохранено 7 дней", parent=self)
            except OSError as error:
                messagebox.showerror("Ошибка записи", str(error), parent=self)
