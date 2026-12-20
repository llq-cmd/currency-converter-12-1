import tkinter as tk
from tkinter import ttk, scrolledtext
from datetime import datetime

import db
import api


class CurrencyConverterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Кредитный калькулятор")
        self.geometry("460x680")

        self.loan_var = tk.StringVar()
        self.loan_time_var = tk.StringVar()
        self.annual_interest_var = tk.StringVar()
        self.base_var = tk.StringVar(value="RUB")
        self.target_var = tk.StringVar(value="USD")
        self.loan_sum = 0.0

        self.create_widgets()
        db.init_db()
        self.update_db()

    def create_widgets(self):
        # Блок кредита
        tk.Label(self, text="Сумма кредита").pack(pady=(10, 0))
        tk.Entry(self, textvariable=self.loan_var).pack()

        tk.Label(self, text="Срок кредита (мес)").pack(pady=(6, 0))
        tk.Entry(self, textvariable=self.loan_time_var).pack()

        tk.Label(self, text="Процентная ставка (%)").pack(pady=(6, 0))
        tk.Entry(self, textvariable=self.annual_interest_var).pack()

        tk.Button(self, text="Рассчитать", command=self.calculate_loan).pack(pady=8)

        # Вывод результатов (3 label)
        self.monthly_label = tk.Label(self, text="Ежемесячный платеж: 0 RUB")
        self.monthly_label.pack()
        self.loan_sum_label = tk.Label(self, text="Сумма всех платежей: 0 RUB")
        self.loan_sum_label.pack()
        self.interest_label = tk.Label(self, text="Начисленные проценты: 0 RUB")
        self.interest_label.pack()

        # Базовая валюта
        tk.Label(self, text="Валюта").pack(pady=(10, 0))
        tk.Label(self, textvariable=self.base_var).pack()

        # Выбор целевой валюты
        tk.Label(self, text="Целевая валюта").pack(pady=(6, 0))
        self.target_entry = ttk.Combobox(
            self,
            textvariable=self.target_var,
            values=["USD", "EUR", "GBP", "CNY", "JPY", "RUB"]
        )
        self.target_entry.pack()

        # Кнопка конвертации
        tk.Button(self, text="Конвертировать", command=self.convert).pack(pady=8)

        # Результат конвертации
        self.result_label = tk.Label(self, text="Результат: 0")
        self.result_label.pack()

        # Кнопка обновления курса
        tk.Button(self, text="Обновить курс", command=self.update_db).pack(pady=8)

        # Логгер
        self.log_text = scrolledtext.ScrolledText(self, height=8, state="disabled")
        self.log_text.pack(fill="both", expand=True, padx=10, pady=5)

    def log(self, message: str):
        now = datetime.now().strftime("%H:%M:%S")
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, f"[{now}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    def is_loan_invalid(self, value: float, message: str) -> bool:
        if value <= 0:
            self.log(message)
            return True
        return False

    def calculate_loan(self):
        try:
            sum_val = float(self.loan_var.get().replace(",", "."))
            months = float(self.loan_time_var.get().replace(",", "."))
            rate = float(self.annual_interest_var.get().replace(",", "."))
        except ValueError:
            self.log("Ошибка: введите корректные числовые значения.")
            return

        if self.is_loan_invalid(sum_val, "Сумма кредита должна быть больше 0."):
            return
        if self.is_loan_invalid(months, "Срок кредита должен быть больше 0."):
            return
        if self.is_loan_invalid(rate, "Процентная ставка должна быть больше 0."):
            return

        self.loan_sum = sum_val
        monthly_rate = rate / 100 / 12

        if monthly_rate == 0:
            monthly_payment = sum_val / months
        else:
            coeff = (monthly_rate * (1 + monthly_rate) ** months) / (
                (1 + monthly_rate) ** months - 1
            )
            monthly_payment = sum_val * coeff

        total_payment = monthly_payment * months
        overpayment = total_payment - sum_val

        self.monthly_label.config(text=f"Ежемесячный платеж: {monthly_payment:.2f} RUB")
        self.loan_sum_label.config(text=f"Сумма всех платежей: {total_payment:.2f} RUB")
        self.interest_label.config(text=f"Начисленные проценты: {overpayment:.2f} RUB")
        self.log(f"Расчёт выполнен: сумма={sum_val:.2f}, срок={months:.0f} мес, ставка={rate:.2f}%")

    def convert(self):
        if self.loan_sum <= 0:
            self.log("Сначала рассчитайте кредит (нужна сумма).")
            return

        target = self.target_var.get()
        if target == "RUB":
            self.result_label.config(text=f"Результат: {self.loan_sum:.2f} RUB")
            return

        rate = db.get_saved_rate(target)
        if rate <= 0:
            self.log(f"Курс для {target} не найден, пробую обновить...")
            self.update_db()
            rate = db.get_saved_rate(target)

        if rate > 0:
            converted = self.loan_sum / rate
            self.result_label.config(text=f"Результат: {converted:.2f} {target}")
            self.log(f"Конвертация: {self.loan_sum:.2f} RUB -> {converted:.2f} {target} (курс {rate})")
        else:
            self.log(f"Не удалось получить курс для {target}.")

    def update_db(self):
        rates = api.fetch_rates()
        if not rates:
            self.log("Не удалось загрузить курсы валют из API.")
            return

        for idx, (currency, rate) in enumerate(rates.items(), start=1):
            db.save_rate(idx, currency, float(rate))
        self.log(f"База данных обновлена: загружено {len(rates)} курсов валют.")


if __name__ == "__main__":
    app = CurrencyConverterApp()
    app.mainloop()
