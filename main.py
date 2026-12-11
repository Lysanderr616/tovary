
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from pathlib import Path
import csv

# ==================================================
# НАСТРОЙКИ
# ==================================================

APP_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = APP_DIR / "products.csv"
OPERATIONS_FILE = APP_DIR / "operations.csv"

CATEGORIES = [
    "Продукты",
    "Бытовая техника",
    "Канцелярские товары",
    "Одежда",
    "Строительные материалы",
    "Другие товары"
]

UNITS = ["шт.", "кг", "л", "м", "упак.", "коробка"]

PRODUCT_FIELDS = [
    "article", "name", "category", "manufacturer",
    "price", "quantity", "unit", "date", "minimum"
]

OPERATION_FIELDS = [
    "date", "article", "name", "operation",
    "amount", "balance"
]


# ==================================================
# РАБОТА С CSV
# ==================================================

def save_csv(filename, fields, rows):
    with open(filename, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def load_csv(filename):
    if not filename.exists():
        return []

    with open(filename, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


# ==================================================
# ГЛАВНОЕ ПРИЛОЖЕНИЕ
# ==================================================

class InventoryApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Система учёта товаров")
        self.root.geometry("1250x780")
        self.root.minsize(900, 650)
        self.root.configure(bg="#edf1f5")

        self.products = []
        self.operations = []
        self.editing_article = None
        self.sort_reverse = False

        self.load_data()
        self.create_style()
        self.create_header()
        self.create_tabs()

        self.refresh_all()

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    # ==================================================
    # ЗАГРУЗКА И СОХРАНЕНИЕ
    # ==================================================

    def load_data(self):
        try:
            self.products = load_csv(PRODUCTS_FILE)
            self.operations = load_csv(OPERATIONS_FILE)

            for p in self.products:
                p["price"] = float(p["price"])
                p["quantity"] = int(p["quantity"])
                p["minimum"] = int(p["minimum"])
                p["total"] = p["price"] * p["quantity"]

        except (OSError, ValueError, KeyError, csv.Error) as error:
            messagebox.showerror(
                "Ошибка загрузки",
                f"Не удалось загрузить данные:\n{error}"
            )
            self.products = []
            self.operations = []

    def save_data(self):
        save_csv(PRODUCTS_FILE, PRODUCT_FIELDS, self.products)
        save_csv(OPERATIONS_FILE, OPERATION_FIELDS, self.operations)

    def log_operation(self, article, name, operation, amount, balance):
        self.operations.append({
            "date": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
            "article": article,
            "name": name,
            "operation": operation,
            "amount": str(amount),
            "balance": str(balance)
        })

        self.save_data()

    # ==================================================
    # ИНТЕРФЕЙС
    # ==================================================

    def create_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TNotebook.Tab",
            padding=(15, 10),
            font=("Arial", 10, "bold")
        )

        style.configure(
            "Treeview",
            rowheight=29,
            font=("Arial", 9)
        )

        style.configure(
            "Treeview.Heading",
            font=("Arial", 9, "bold"),
            background="#dce5ef"
        )

        style.configure(
            "TButton",
            padding=7,
            font=("Arial", 9)
        )

    def create_header(self):
        header = tk.Frame(self.root, bg="#172b4d", height=75)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="📦 СИСТЕМА УЧЁТА ТОВАРОВ",
            bg="#172b4d",
            fg="white",
            font=("Arial", 19, "bold")
        ).pack(side="left", padx=22, pady=18)

        tk.Label(
            header,
            text="Inventory Management",
            bg="#172b4d",
            fg="#b8c7df",
            font=("Arial", 10)
        ).pack(side="right", padx=22)

    def create_tabs(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=10)

        self.tab_products = ttk.Frame(self.tabs)
        self.tab_operations = ttk.Frame(self.tabs)
        self.tab_journal = ttk.Frame(self.tabs)
        self.tab_reports = ttk.Frame(self.tabs)

        self.tabs.add(self.tab_products, text="Товары")
        self.tabs.add(self.tab_operations, text="Приход / Расход")
        self.tabs.add(self.tab_journal, text="Журнал операций")
        self.tabs.add(self.tab_reports, text="Отчёты")

        self.create_products_tab()
        self.create_operations_tab()
        self.create_journal_tab()
        self.create_reports_tab()

    def make_entry(self, parent, label, row, col, width=23):
        tk.Label(
            parent,
            text=label,
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#344563"
        ).grid(row=row, column=col, padx=8, pady=(7, 2), sticky="w")

        entry = ttk.Entry(parent, width=width)
        entry.grid(row=row + 1, column=col, padx=8, pady=3, sticky="ew")

        return entry

    # ==================================================
    # ВКЛАДКА ТОВАРЫ
    # ==================================================

    def create_products_tab(self):
        tab = self.tab_products
        tab.configure(padding=10)

        tk.Label(
            tab,
            text="Каталог товаров",
            font=("Arial", 17, "bold")
        ).pack(anchor="w", pady=8)

        form = tk.LabelFrame(
            tab,
            text=" Информация о товаре ",
            padx=10,
            pady=8,
            font=("Arial", 10, "bold")
        )
        form.pack(fill="x", pady=5)

        self.fields = {}

        labels = [
            ("Артикул", "article"),
            ("Название", "name"),
            ("Производитель", "manufacturer"),
            ("Цена (₸)", "price"),
            ("Количество", "quantity"),
            ("Минимальный остаток", "minimum")
        ]

        for i, (label, key) in enumerate(labels):
            row = (i // 3) * 2
            col = i % 3
            self.fields[key] = self.make_entry(
                form, label, row, col, 25
            )

        tk.Label(form, text="Категория").grid(
            row=4, column=0, padx=8, pady=5, sticky="w"
        )

        self.category = ttk.Combobox(
            form,
            values=CATEGORIES,
            state="readonly",
            width=23
        )
        self.category.grid(row=5, column=0, padx=8, sticky="ew")
        self.category.set(CATEGORIES[0])

        tk.Label(form, text="Единица измерения").grid(
            row=4, column=1, padx=8, pady=5, sticky="w"
        )

        self.unit = ttk.Combobox(
            form,
            values=UNITS,
            state="readonly",
            width=23
        )
        self.unit.grid(row=5, column=1, padx=8, sticky="ew")
        self.unit.set("шт.")

        tk.Label(form, text="Дата поступления (ДД.ММ.ГГГГ)").grid(
            row=4, column=2, padx=8, pady=5, sticky="w"
        )

        self.date_entry = ttk.Entry(form, width=25)
        self.date_entry.grid(row=5, column=2, padx=8, sticky="ew")
        self.date_entry.insert(
            0, datetime.now().strftime("%d.%m.%Y")
        )

        buttons = tk.Frame(tab)
        buttons.pack(fill="x", pady=7)

        ttk.Button(
            buttons,
            text="Добавить товар",
            command=self.add_product
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons,
            text="Изменить товар",
            command=self.edit_product
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons,
            text="Удалить товар",
            command=self.delete_product
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons,
            text="Очистить форму",
            command=self.clear_form
        ).pack(side="left", padx=4)

        # ПОИСК И ФИЛЬТРЫ

        filters = tk.Frame(tab)
        filters.pack(fill="x", pady=7)

        tk.Label(filters, text="Поиск:").pack(side="left", padx=3)

        self.search_entry = ttk.Entry(filters, width=23)
        self.search_entry.pack(side="left", padx=4)

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.refresh_products()
        )

        ttk.Button(
            filters,
            text="Найти",
            command=self.refresh_products
        ).pack(side="left", padx=3)

        tk.Label(filters, text="Категория:").pack(side="left", padx=4)

        self.filter_category = ttk.Combobox(
            filters,
            values=["Все"] + CATEGORIES,
            state="readonly",
            width=20
        )
        self.filter_category.set("Все")
        self.filter_category.pack(side="left", padx=3)
        self.filter_category.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_products()
        )

        tk.Label(filters, text="Наличие:").pack(side="left", padx=4)

        self.filter_stock = ttk.Combobox(
            filters,
            values=["Все", "В наличии", "Нет в наличии", "Низкий остаток"],
            state="readonly",
            width=17
        )
        self.filter_stock.set("Все")
        self.filter_stock.pack(side="left", padx=3)
        self.filter_stock.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_products()
        )

        ttk.Button(
            filters,
            text="Показать все",
            command=self.reset_filters
        ).pack(side="left", padx=5)

        # ТАБЛИЦА

        table_frame = tk.Frame(tab)
        table_frame.pack(fill="both", expand=True, pady=5)

        columns = (
            "article", "name", "category", "manufacturer",
            "price", "quantity", "total"
        )

        self.product_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "article": "Артикул",
            "name": "Название",
            "category": "Категория",
            "manufacturer": "Производитель",
            "price": "Цена (₸)",
            "quantity": "Количество",
            "total": "Стоимость (₸)"
        }

        widths = [95, 150, 150, 130, 100, 100, 130]

        for col, width in zip(columns, widths):
            self.product_tree.heading(
                col,
                text=headings[col],
                command=lambda c=col: self.sort_products(c)
            )
            self.product_tree.column(
                col,
                width=width,
                minwidth=70,
                anchor="center"
            )

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.product_tree.yview
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.product_tree.xview
        )

        self.product_tree.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.product_tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.product_tree.tag_configure(
            "low",
            background="#ffcaca",
            foreground="#9c0000"
        )

        self.product_tree.tag_configure(
            "normal",
            background="white"
        )

        self.product_tree.bind(
            "<Double-1>",
            lambda event: self.edit_product()
        )

        bottom = tk.Frame(tab)
        bottom.pack(fill="x", pady=6)

        self.stats_label = tk.Label(
            bottom,
            text="Товаров: 0 | Единиц: 0 | Общая стоимость: 0 ₸",
            font=("Arial", 10, "bold"),
            fg="#172b4d"
        )
        self.stats_label.pack(side="left")

        ttk.Button(
            bottom,
            text="Подробности",
            command=self.show_details
        ).pack(side="right", padx=5)

        ttk.Button(
            bottom,
            text="Список для закупки",
            command=self.show_purchase_list
        ).pack(side="right", padx=5)

    # ==================================================
    # ПОЛУЧЕНИЕ ДАННЫХ ФОРМЫ
    # ==================================================

    def get_form_data(self):
        data = {
            key: entry.get().strip()
            for key, entry in self.fields.items()
        }

        for key, value in data.items():
            if not value:
                raise ValueError("Заполните все обязательные поля.")

        if data["article"] != data["article"].strip():
            raise ValueError("Неверный артикул.")

        try:
            price = float(data["price"].replace(",", "."))
            quantity = int(data["quantity"])
            minimum = int(data["minimum"])
        except ValueError:
            raise ValueError(
                "Цена должна быть числом, количество и минимум — целыми числами."
            )

        if price <= 0 or quantity <= 0:
            raise ValueError(
                "Цена и количество должны быть положительными."
            )

        if minimum < 0:
            raise ValueError("Минимальный остаток не может быть отрицательным.")

        try:
            date = datetime.strptime(
                self.date_entry.get().strip(),
                "%d.%m.%Y"
            )
        except ValueError:
            raise ValueError(
                "Введите дату в формате ДД.ММ.ГГГГ."
            )

        if not self.category.get() or not self.unit.get():
            raise ValueError("Выберите категорию и единицу измерения.")

        return {
            "article": data["article"],
            "name": data["name"],
            "category": self.category.get(),
            "manufacturer": data["manufacturer"],
            "price": price,
            "quantity": quantity,
            "unit": self.unit.get(),
            "date": date.strftime("%d.%m.%Y"),
            "minimum": minimum,
            "total": price * quantity
        }

    # ==================================================
    # ДОБАВЛЕНИЕ ТОВАРА
    # ==================================================

    def add_product(self):
        try:
            product = self.get_form_data()

            if any(
                p["article"].lower() == product["article"].lower()
                for p in self.products
            ):
                raise ValueError("Такой артикул уже существует.")

            self.products.append(product)

            self.log_operation(
                product["article"],
                product["name"],
                "Добавление",
                product["quantity"],
                product["quantity"]
            )

            self.clear_form()
            self.refresh_all()

            messagebox.showinfo(
                "Успешно",
                "Товар успешно добавлен!"
            )

            if product["quantity"] <= product["minimum"]:
                messagebox.showwarning(
                    "Низкий остаток",
                    "Количество товара достигло минимального остатка или ниже него."
                )

        except ValueError as error:
            messagebox.showerror("Ошибка", str(error))

        except (OSError, csv.Error) as error:
            messagebox.showerror("Ошибка сохранения", str(error))

    # ==================================================
    # РЕДАКТИРОВАНИЕ
    # ==================================================

    def get_selected_product(self):
        selected = self.product_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Внимание",
                "Сначала выберите товар в таблице."
            )
            return None

        article = self.product_tree.item(
            selected[0], "values"
        )[0]

        return next(
            (p for p in self.products if p["article"] == article),
            None
        )

    def edit_product(self):
        product = self.get_selected_product()

        if not product:
            return

        self.editing_article = product["article"]

        for key in self.fields:
            self.fields[key].delete(0, tk.END)
            self.fields[key].insert(0, str(product[key]))

        self.category.set(product["category"])
        self.unit.set(product["unit"])

        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, product["date"])

        messagebox.showinfo(
            "Редактирование",
            "Данные загружены в форму.\n"
            "Измените необходимые поля и нажмите «Сохранить изменения»."
        )

        # Кнопка добавления временно становится кнопкой сохранения.
        self.add_button_mode()

    def add_button_mode(self):
        for widget in self.tab_products.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, ttk.Button) and child.cget("text") == "Добавить товар":
                        child.config(
                            text="Сохранить изменения",
                            command=self.save_edit
                        )
                        return

    def save_edit(self):
        try:
            product = self.get_form_data()

            if product["article"] != self.editing_article:
                if any(
                    p["article"].lower() == product["article"].lower()
                    for p in self.products
                ):
                    raise ValueError("Новый артикул уже используется.")

            old = next(
                p for p in self.products
                if p["article"] == self.editing_article
            )

            old_article = old["article"]
            old_name = old["name"]
            old_quantity = old["quantity"]

            index = self.products.index(old)
            self.products[index] = product

            # Обновляем артикул и название в журнале.
            for operation in self.operations:
                if operation["article"] == old_article:
                    operation["article"] = product["article"]
                    operation["name"] = product["name"]

            self.operations.append({
                "date": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
                "article": product["article"],
                "name": product["name"],
                "operation": "Изменение",
                "amount": str(product["quantity"] - old_quantity),
                "balance": str(product["quantity"])
            })

            self.editing_article = None
            self.reset_add_button()
            self.clear_form()
            self.refresh_all()

            messagebox.showinfo(
                "Успешно",
                f"Товар «{old_name}» изменён."
            )

        except (ValueError, StopIteration) as error:
            messagebox.showerror("Ошибка", str(error))

        except (OSError, csv.Error) as error:
            messagebox.showerror("Ошибка сохранения", str(error))

    def reset_add_button(self):
        for widget in self.tab_products.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, ttk.Button) and child.cget("text") == "Сохранить изменения":
                        child.config(
                            text="Добавить товар",
                            command=self.add_product
                        )

    def clear_form(self):
        for entry in self.fields.values():
            entry.delete(0, tk.END)

        self.category.set(CATEGORIES[0])
        self.unit.set("шт.")

        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(
            0, datetime.now().strftime("%d.%m.%Y")
        )

        self.editing_article = None
        self.reset_add_button()

    # ==================================================
    # УДАЛЕНИЕ
    # ==================================================

    def delete_product(self):
        product = self.get_selected_product()

        if not product:
            return

        if messagebox.askyesno(
            "Подтверждение удаления",
            f"Удалить товар «{product['name']}»?"
        ):
            article = product["article"]

            self.products.remove(product)

            self.log_operation(
                article,
                product["name"],
                "Удаление",
                product["quantity"],
                0
            )

            self.refresh_all()

            messagebox.showinfo(
                "Удаление",
                "Товар успешно удалён."
            )

    # ==================================================
    # ПОИСК, ФИЛЬТРЫ, СОРТИРОВКА
    # ==================================================

    def reset_filters(self):
        self.search_entry.delete(0, tk.END)
        self.filter_category.set("Все")
        self.filter_stock.set("Все")
        self.refresh_products()

    def refresh_products(self):
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)

        search = self.search_entry.get().lower().strip()
        category = self.filter_category.get()
        stock = self.filter_stock.get()

        for p in self.products:
            text = (
                p["article"] + " " +
                p["name"] + " " +
                p["manufacturer"]
            ).lower()

            if search and search not in text:
                continue

            if category != "Все" and p["category"] != category:
                continue

            if stock == "В наличии" and p["quantity"] <= 0:
                continue

            if stock == "Нет в наличии" and p["quantity"] != 0:
                continue

            if stock == "Низкий остаток" and p["quantity"] > p["minimum"]:
                continue

            tag = (
                "low"
                if p["quantity"] <= p["minimum"]
                else "normal"
            )

            self.product_tree.insert(
                "",
                "end",
                values=(
                    p["article"],
                    p["name"],
                    p["category"],
                    p["manufacturer"],
                    f"{p['price']:,.2f}",
                    p["quantity"],
                    f"{p['total']:,.2f}"
                ),
                tags=(tag,)
            )

    def sort_products(self, column):
        keys = {
            "article": "article",
            "name": "name",
            "category": "category",
            "manufacturer": "manufacturer",
            "price": "price",
            "quantity": "quantity",
            "total": "total"
        }

        key = keys[column]

        self.products.sort(
            key=lambda p: p[key],
            reverse=self.sort_reverse
        )

        self.sort_reverse = not self.sort_reverse
        self.refresh_products()

    # ==================================================
    # СТАТИСТИКА
    # ==================================================

    def update_statistics(self):
        count = len(self.products)

        units = sum(p["quantity"] for p in self.products)

        total = sum(p["price"] * p["quantity"] for p in self.products)

        self.stats_label.config(
            text=(
                f"Наименований: {count} | "
                f"Единиц: {units} | "
                f"Общая стоимость: {total:,.2f} ₸"
            )
        )

    def refresh_all(self):
        self.refresh_products()
        self.update_statistics()
        self.refresh_journal()
        self.refresh_operation_combo()
        self.update_report()

    # ==================================================
    # ПРИХОД И РАСХОД
    # ==================================================

    def create_operations_tab(self):
        tab = self.tab_operations
        tab.configure(padding=20)

        tk.Label(
            tab,
            text="Складские операции",
            font=("Arial", 18, "bold")
        ).pack(anchor="w", pady=12)

        frame = tk.LabelFrame(
            tab,
            text="Приход или расход товара",
            padx=25,
            pady=25
        )
        frame.pack(fill="x", pady=15)

        tk.Label(frame, text="Товар").grid(
            row=0, column=0, padx=10, pady=10
        )

        self.operation_product = ttk.Combobox(
            frame,
            state="readonly",
            width=45
        )
        self.operation_product.grid(
            row=0, column=1, padx=10
        )

        tk.Label(frame, text="Количество").grid(
            row=1, column=0, padx=10, pady=10
        )

        self.operation_amount = ttk.Entry(frame, width=48)
        self.operation_amount.grid(
            row=1, column=1, padx=10
        )

        tk.Label(frame, text="Тип операции").grid(
            row=2, column=0, padx=10, pady=10
        )

        self.operation_type = ttk.Combobox(
            frame,
            values=["Приход", "Расход"],
            state="readonly",
            width=45
        )
        self.operation_type.grid(
            row=2, column=1, padx=10
        )
        self.operation_type.set("Приход")

        ttk.Button(
            frame,
            text="Выполнить операцию",
            command=self.perform_operation
        ).grid(row=3, column=0, columnspan=2, pady=20)

        self.operation_info = tk.Label(
            tab,
            text="Выберите товар для выполнения операции.",
            font=("Arial", 11),
            fg="#172b4d"
        )
        self.operation_info.pack(pady=15)

        ttk.Button(
            tab,
            text="Обновить список товаров",
            command=self.refresh_operation_combo
        ).pack(pady=10)

    def refresh_operation_combo(self):
        if not hasattr(self, "operation_product"):
            return

        values = [
            f"{p['article']} | {p['name']} | Остаток: {p['quantity']}"
            for p in self.products
        ]

        self.operation_product["values"] = values

        if values and self.operation_product.get() not in values:
            self.operation_product.current(0)

    def perform_operation(self):
        selected = self.operation_product.get()

        if not selected:
            messagebox.showerror("Ошибка", "Выберите товар.")
            return

        try:
            amount = int(self.operation_amount.get())

            if amount <= 0:
                raise ValueError("Количество должно быть больше нуля.")

            article = selected.split(" | ")[0]

            product = next(
                p for p in self.products
                if p["article"] == article
            )

            operation = self.operation_type.get()

            if operation == "Приход":
                product["quantity"] += amount

            elif operation == "Расход":
                if amount > product["quantity"]:
                    raise ValueError(
                        "Недостаточно товара на складе."
                    )

                product["quantity"] -= amount

            else:
                raise ValueError("Выберите тип операции.")

            product["total"] = (
                product["price"] * product["quantity"]
            )

            self.log_operation(
                product["article"],
                product["name"],
                operation,
                amount,
                product["quantity"]
            )

            self.operation_amount.delete(0, tk.END)

            self.refresh_all()

            self.operation_info.config(
                text=(
                    f"Операция «{operation}» выполнена. "
                    f"Новый остаток: {product['quantity']} "
                    f"{product['unit']}"
                )
            )

            messagebox.showinfo(
                "Успешно",
                f"Операция выполнена!\n"
                f"Текущий остаток: {product['quantity']}"
            )

            if product["quantity"] <= product["minimum"]:
                messagebox.showwarning(
                    "Внимание",
                    f"Низкий остаток товара: {product['name']}"
                )

        except ValueError as error:
            messagebox.showerror("Ошибка", str(error))

        except StopIteration:
            messagebox.showerror("Ошибка", "Товар не найден.")

        except (OSError, csv.Error) as error:
            messagebox.showerror("Ошибка сохранения", str(error))

    # ==================================================
    # ЖУРНАЛ ОПЕРАЦИЙ
    # ==================================================

    def create_journal_tab(self):
        tab = self.tab_journal
        tab.configure(padding=12)

        tk.Label(
            tab,
            text="Журнал складских операций",
            font=("Arial", 17, "bold")
        ).pack(anchor="w", pady=10)

        frame = tk.Frame(tab)
        frame.pack(fill="both", expand=True)

        columns = (
            "date", "article", "name",
            "operation", "amount", "balance"
        )

        self.journal_tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        headings = [
            "Дата",
            "Артикул",
            "Название",
            "Операция",
            "Количество",
            "Остаток"
        ]

        widths = [165, 100, 190, 120, 110, 110]

        for col, heading, width in zip(columns, headings, widths):
            self.journal_tree.heading(col, text=heading)
            self.journal_tree.column(
                col,
                width=width,
                minwidth=70,
                anchor="center"
            )

        vertical = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.journal_tree.yview
        )

        horizontal = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=self.journal_tree.xview
        )

        self.journal_tree.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.journal_tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        ttk.Button(
            tab,
            text="Обновить журнал",
            command=self.refresh_journal
        ).pack(anchor="e", pady=8)

    def refresh_journal(self):
        if not hasattr(self, "journal_tree"):
            return

        for item in self.journal_tree.get_children():
            self.journal_tree.delete(item)

        for op in reversed(self.operations):
            self.journal_tree.insert(
                "",
                "end",
                values=(
                    op["date"],
                    op["article"],
                    op["name"],
                    op["operation"],
                    op["amount"],
                    op["balance"]
                )
            )

    # ==================================================
    # ПОДРОБНОСТИ ТОВАРА
    # ==================================================

    def show_details(self):
        product = self.get_selected_product()

        if not product:
            return

        win = tk.Toplevel(self.root)
        win.title("Подробности товара")
        win.geometry("600x620")
        win.configure(bg="white")

        tk.Label(
            win,
            text=product["name"],
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#172b4d"
        ).pack(pady=15)

        details = [
            ("Артикул", product["article"]),
            ("Категория", product["category"]),
            ("Производитель", product["manufacturer"]),
            ("Цена", f"{product['price']:,.2f} ₸"),
            ("Количество", f"{product['quantity']} {product['unit']}"),
            ("Дата поступления", product["date"]),
            ("Минимальный остаток", str(product["minimum"])),
            ("Общая стоимость", f"{product['total']:,.2f} ₸")
        ]

        for label, value in details:
            tk.Label(
                win,
                text=f"{label}: {value}",
                font=("Arial", 11),
                bg="white"
            ).pack(anchor="w", padx=30, pady=5)

        status = (
            "Низкий остаток!"
            if product["quantity"] <= product["minimum"]
            else "Остаток в норме"
        )

        tk.Label(
            win,
            text=status,
            bg="white",
            fg="red" if product["quantity"] <= product["minimum"] else "green",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=30, pady=10)

        tk.Label(
            win,
            text="Последние операции",
            bg="white",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=30, pady=10)

        tree = ttk.Treeview(
            win,
            columns=("date", "operation", "amount", "balance"),
            show="headings",
            height=7
        )

        for col, heading in [
            ("date", "Дата"),
            ("operation", "Операция"),
            ("amount", "Количество"),
            ("balance", "Остаток")
        ]:
            tree.heading(col, text=heading)
            tree.column(col, width=120)

        tree.pack(fill="x", padx=20, pady=5)

        history = [
            op for op in self.operations
            if op["article"] == product["article"]
        ]

        for op in reversed(history[-10:]):
            tree.insert(
                "",
                "end",
                values=(
                    op["date"],
                    op["operation"],
                    op["amount"],
                    op["balance"]
                )
            )

    # ==================================================
    # СПИСОК ДЛЯ ЗАКУПКИ
    # ==================================================

    def show_purchase_list(self):
        win = tk.Toplevel(self.root)
        win.title("Список товаров для закупки")
        win.geometry("650x400")

        tk.Label(
            win,
            text="Товары с низким остатком",
            font=("Arial", 15, "bold")
        ).pack(pady=12)

        tree = ttk.Treeview(
            win,
            columns=("article", "name", "quantity", "minimum", "need"),
            show="headings"
        )

        for col, heading in [
            ("article", "Артикул"),
            ("name", "Название"),
            ("quantity", "Остаток"),
            ("minimum", "Минимум"),
            ("need", "Недостающее количество")
        ]:
            tree.heading(col, text=heading)
            tree.column(col, width=120)

        tree.pack(fill="both", expand=True, padx=12, pady=10)

        for p in self.products:
            if p["quantity"] <= p["minimum"]:
                tree.insert(
                    "",
                    "end",
                    values=(
                        p["article"],
                        p["name"],
                        p["quantity"],
                        p["minimum"],
                        max(0, p["minimum"] - p["quantity"])
                    )
                )

    # ==================================================
    # ОТЧЁТЫ
    # ==================================================

    def create_reports_tab(self):
        tab = self.tab_reports
        tab.configure(padding=15)

        tk.Label(
            tab,
            text="Отчёт по складу",
            font=("Arial", 18, "bold")
        ).pack(anchor="w", pady=10)

        self.report_text = tk.Text(
            tab,
            font=("Consolas", 11),
            bg="white",
            fg="#172b4d",
            padx=15,
            pady=15
        )

        self.report_text.pack(fill="both", expand=True, pady=10)

        buttons = tk.Frame(tab)
        buttons.pack(fill="x")

        ttk.Button(
            buttons,
            text="Обновить отчёт",
            command=self.update_report
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Сохранить отчёт в TXT",
            command=self.export_report
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Экспорт товаров в CSV",
            command=self.export_products
        ).pack(side="left", padx=5)

    def generate_report(self):
        count = len(self.products)

        units = sum(
            p["quantity"] for p in self.products
        )

        total = sum(
            p["price"] * p["quantity"]
            for p in self.products
        )

        low = [
            p for p in self.products
            if p["quantity"] <= p["minimum"]
        ]

        empty = [
            p for p in self.products
            if p["quantity"] == 0
        ]

        report = []
        report.append("ОТЧЁТ ПО СИСТЕМЕ УЧЁТА ТОВАРОВ")
        report.append("=" * 55)
        report.append(
            "Дата формирования: " +
            datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        )
        report.append("")
        report.append(f"Количество наименований: {count}")
        report.append(f"Общее количество единиц: {units}")
        report.append(f"Общая стоимость склада: {total:,.2f} ₸")
        report.append("")
        report.append("ТОВАРЫ С НИЗКИМ ОСТАТКОМ")
        report.append("-" * 55)

        if low:
            for p in low:
                report.append(
                    f"{p['article']} | {p['name']} | "
                    f"Остаток: {p['quantity']} | "
                    f"Минимум: {p['minimum']}"
                )
        else:
            report.append("Таких товаров нет.")

        report.append("")
        report.append("ОТСУТСТВУЮЩИЕ ТОВАРЫ")
        report.append("-" * 55)

        if empty:
            for p in empty:
                report.append(
                    f"{p['article']} | {p['name']}"
                )
        else:
            report.append("Отсутствующих товаров нет.")

        return "\n".join(report)

    def update_report(self):
        if not hasattr(self, "report_text"):
            return

        self.report_text.delete("1.0", tk.END)
        self.report_text.insert("1.0", self.generate_report())

    def export_report(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстовый файл", "*.txt")],
            initialfile="inventory_report.txt"
        )

        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(self.generate_report())

            messagebox.showinfo(
                "Успешно",
                "Отчёт сохранён."
            )

        except OSError as error:
            messagebox.showerror("Ошибка", str(error))

    def export_products(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV файлы", "*.csv")],
            initialfile="products_export.csv"
        )

        if not path:
            return

        try:
            save_csv(path, PRODUCT_FIELDS, self.products)

            messagebox.showinfo(
                "Экспорт",
                "Список товаров экспортирован."
            )

        except (OSError, csv.Error) as error:
            messagebox.showerror("Ошибка", str(error))

    # ==================================================
    # ЗАВЕРШЕНИЕ
    # ==================================================

    def close_app(self):
        try:
            self.save_data()
            self.root.destroy()

        except (OSError, csv.Error) as error:
            messagebox.showerror(
                "Ошибка сохранения",
                str(error)
            )


# ==================================================
# ЗАПУСК ПРОГРАММЫ
# ==================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryApp(root)
    root.mainloop()
