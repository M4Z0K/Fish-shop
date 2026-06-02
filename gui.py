import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from services.fish_service import FishService
from services.product_service import ProductService
from services.analytics_service import AnalyticsService


class FishShopApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Магазин аквариумных рыбок")
        self.root.geometry("1300x700")
        self.root.configure(bg='#f0f0f0')

        # Создаём меню
        self.create_menu()

        # Создаём вкладки
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладки
        self.create_fish_tab()
        self.create_products_tab()
        self.create_analytics_tab()

    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выход", command=self.root.quit)

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Справка", menu=help_menu)
        help_menu.add_command(label="О программе", command=self.show_about)

    def show_about(self):
        messagebox.showinfo("О программе",
                            "Магазин аквариумных рыбок\nВерсия 1.0\n\n"
                            "Управление рыбами, товарами и аналитика")

    # ==================== ВКЛАДКА "РЫБЫ" ====================
    def create_fish_tab(self):
        self.fish_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.fish_frame, text="Рыбы")

        # Панель управления
        control_frame = ttk.LabelFrame(self.fish_frame, text="Управление", padding=10)
        control_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(control_frame, text="Обновить список", command=self.load_fish).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Добавить рыбу", command=self.add_fish_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Редактировать", command=self.edit_fish_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Удалить", command=self.delete_fish_dialog).pack(side=tk.LEFT, padx=5)

        # Таблица для отображения рыб (с колонкой ID)
        columns = ("ID", "Вид", "Цена", "Статус", "Аквариум")
        self.fish_tree = ttk.Treeview(self.fish_frame, columns=columns, show="headings", height=20)

        self.fish_tree.heading("ID", text="ID")
        self.fish_tree.heading("Вид", text="Вид")
        self.fish_tree.heading("Цена", text="Цена")
        self.fish_tree.heading("Статус", text="Статус")
        self.fish_tree.heading("Аквариум", text="Аквариум")

        self.fish_tree.column("ID", width=50)
        self.fish_tree.column("Вид", width=200)
        self.fish_tree.column("Цена", width=100)
        self.fish_tree.column("Статус", width=150)
        self.fish_tree.column("Аквариум", width=200)

        self.fish_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Полосы прокрутки
        scroll_y = ttk.Scrollbar(self.fish_frame, orient=tk.VERTICAL, command=self.fish_tree.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.fish_tree.configure(yscrollcommand=scroll_y.set)

        # Загружаем данные
        self.load_fish()

    def load_fish(self):
        """Загружает список рыб из БД"""
        for item in self.fish_tree.get_children():
            self.fish_tree.delete(item)

        try:
            fish_list = FishService.get_all_fish()
            for fish in fish_list:
                self.fish_tree.insert("", tk.END, values=(
                    fish[0],  # ID
                    fish[1],  # Вид
                    f"{fish[2]:.2f}",  # Цена
                    fish[3],  # Статус
                    fish[4] if fish[4] else "-"  # Аквариум
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить список рыб: {e}")

    def get_selected_fish_id(self):
        """Возвращает ID выбранной рыбы или None"""
        selected = self.fish_tree.selection()
        if not selected:
            return None
        return self.fish_tree.item(selected[0])['values'][0]

    def add_fish_dialog(self):
        """Диалог добавления новой рыбы"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавление рыбы")
        dialog.geometry("400x400")
        dialog.transient(self.root)
        dialog.grab_set()

        # Загружаем справочники
        species = FishService.get_fish_species()
        aquariums = FishService.get_aquariums()

        # Вид
        ttk.Label(dialog, text="Вид:").pack(pady=(10, 0))
        species_var = tk.StringVar()
        species_combo = ttk.Combobox(dialog, textvariable=species_var, state="readonly", width=50)
        species_combo['values'] = [f"{s[0]} - {s[1]}" for s in species]
        species_combo.pack(pady=5)

        # Аквариум
        ttk.Label(dialog, text="Аквариум:").pack(pady=(10, 0))
        aquarium_var = tk.StringVar()
        aquarium_combo = ttk.Combobox(dialog, textvariable=aquarium_var, state="readonly", width=50)
        aquarium_combo['values'] = [f"{a[0]} - {a[1]}" for a in aquariums]
        aquarium_combo.pack(pady=5)

        # Закупочная цена
        ttk.Label(dialog, text="Закупочная цена (руб):").pack(pady=(10, 0))
        purch_price_entry = ttk.Entry(dialog)
        purch_price_entry.pack(pady=5)

        # Цена продажи
        ttk.Label(dialog, text="Цена продажи (руб):").pack(pady=(10, 0))
        sell_price_entry = ttk.Entry(dialog)
        sell_price_entry.pack(pady=5)

        def save():
            try:
                species_id = int(species_var.get().split(" - ")[0]) if species_var.get() else None
                aquarium_id = int(aquarium_var.get().split(" - ")[0]) if aquarium_var.get() else None
                purch_price = float(purch_price_entry.get())
                sell_price = float(sell_price_entry.get())

                if not species_id:
                    messagebox.showerror("Ошибка", "Выберите вид рыбы")
                    return

                FishService.add_fish(species_id, aquarium_id, purch_price, sell_price)
                messagebox.showinfo("Успех", "Рыба успешно добавлена")
                dialog.destroy()
                self.load_fish()
            except ValueError as e:
                messagebox.showerror("Ошибка", f"Некорректный ввод данных: {e}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить рыбу: {e}")

        ttk.Button(dialog, text="Сохранить", command=save).pack(pady=20)

    def edit_fish_dialog(self):
        """Диалог редактирования рыбы с возможностью ввода ID вручную"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование рыбы")
        dialog.geometry("500x500")
        dialog.transient(self.root)
        dialog.grab_set()

        # === Блок выбора/ввода ID ===
        id_frame = ttk.LabelFrame(dialog, text="Выбор рыбы", padding=10)
        id_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(id_frame, text="ID рыбы:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        fish_id_var = tk.StringVar()
        fish_id_entry = ttk.Entry(id_frame, textvariable=fish_id_var, width=15)
        fish_id_entry.grid(row=0, column=1, padx=5, pady=5)

        def load_fish_by_id():
            """Загружает данные рыбы по введённому ID"""
            try:
                fish_id = int(fish_id_var.get())
                fish_data = FishService.get_fish_by_id(fish_id)
                if fish_data:
                    species_var.set(fish_data[1] if fish_data[1] else "")
                    price_var.set(str(fish_data[5]))
                    status_var.set(fish_data[6] if fish_data[6] else "")
                    aquarium_var.set(fish_data[3] if fish_data[3] else "-")
                    messagebox.showinfo("Успех", f"Данные рыбы с ID {fish_id} загружены")
                else:
                    messagebox.showerror("Ошибка", f"Рыба с ID {fish_id} не найдена")
                    species_var.set("")
                    price_var.set("")
                    status_var.set("")
                    aquarium_var.set("")
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректный ID")

        ttk.Button(id_frame, text="Загрузить по ID", command=load_fish_by_id).grid(row=0, column=2, padx=5, pady=5)

        def select_from_table():
            """Выбирает рыбу из текущей таблицы"""
            selected = self.fish_tree.selection()
            if selected:
                fish_id = self.fish_tree.item(selected[0])['values'][0]
                fish_id_var.set(str(fish_id))
                load_fish_by_id()
            else:
                messagebox.showwarning("Предупреждение", "Сначала выберите рыбу в таблице")

        ttk.Button(id_frame, text="Выбрать из таблицы", command=select_from_table).grid(row=1, column=0, columnspan=3,
                                                                                        pady=5)

        # === Информация о рыбе ===
        info_frame = ttk.LabelFrame(dialog, text="Информация о рыбе", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(info_frame, text="Вид:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        species_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=species_var, state="readonly", width=30).grid(row=0, column=1, padx=5,
                                                                                         pady=5)

        ttk.Label(info_frame, text="Аквариум:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        aquarium_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=aquarium_var, state="readonly", width=30).grid(row=1, column=1, padx=5,
                                                                                          pady=5)

        # === Блок редактирования ===
        edit_frame = ttk.LabelFrame(dialog, text="Редактирование", padding=10)
        edit_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(edit_frame, text="Новая цена продажи (руб):").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        price_var = tk.StringVar()
        price_entry = ttk.Entry(edit_frame, textvariable=price_var, width=20)
        price_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(edit_frame, text="Новый статус:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        status_var = tk.StringVar()
        status_combo = ttk.Combobox(edit_frame, textvariable=status_var, state="readonly", width=18)
        status_combo['values'] = ['На карантине', 'В продаже', 'Продан', 'Утилизирован']
        status_combo.grid(row=1, column=1, padx=5, pady=5)

        # === Кнопки ===
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)

        def save():
            try:
                fish_id = int(fish_id_var.get())
                new_price = float(price_var.get())
                new_status = status_var.get()
                if not new_status:
                    messagebox.showerror("Ошибка", "Выберите статус")
                    return
                FishService.update_fish(fish_id, new_price, new_status)
                messagebox.showinfo("Успех", f"Рыба с ID {fish_id} успешно обновлена")
                dialog.destroy()
                self.load_fish()
            except ValueError:
                messagebox.showerror("Ошибка", "Некорректный ID или цена")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось обновить рыбу: {e}")

        ttk.Button(button_frame, text="Сохранить изменения", command=save).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.LEFT, padx=10)

    def delete_fish_dialog(self):
        """Диалог удаления рыбы с возможностью ввода ID вручную"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Удаление рыбы")
        dialog.geometry("400x350")
        dialog.transient(self.root)
        dialog.grab_set()

        # === Блок выбора/ввода ID ===
        id_frame = ttk.LabelFrame(dialog, text="Выбор рыбы для удаления", padding=10)
        id_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(id_frame, text="ID рыбы:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        fish_id_var = tk.StringVar()
        fish_id_entry = ttk.Entry(id_frame, textvariable=fish_id_var, width=15)
        fish_id_entry.grid(row=0, column=1, padx=5, pady=5)

        # Поля для отображения информации о рыбе
        info_frame = ttk.LabelFrame(dialog, text="Информация о рыбе", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        species_var = tk.StringVar()
        price_var = tk.StringVar()
        status_var = tk.StringVar()
        aquarium_var = tk.StringVar()

        ttk.Label(info_frame, text="Вид:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(info_frame, textvariable=species_var, state="readonly", width=30).grid(row=0, column=1, padx=5,
                                                                                         pady=5)

        ttk.Label(info_frame, text="Цена:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(info_frame, textvariable=price_var, state="readonly", width=20).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(info_frame, text="Статус:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(info_frame, textvariable=status_var, state="readonly", width=20).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(info_frame, text="Аквариум:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(info_frame, textvariable=aquarium_var, state="readonly", width=30).grid(row=3, column=1, padx=5,
                                                                                          pady=5)

        def load_fish_info():
            try:
                fish_id = int(fish_id_var.get())
                fish_data = FishService.get_fish_by_id(fish_id)
                if fish_data:
                    species_var.set(fish_data[1] if fish_data[1] else "-")
                    price_var.set(str(fish_data[5]) if fish_data[5] else "-")
                    status_var.set(fish_data[6] if fish_data[6] else "-")
                    aquarium_var.set(fish_data[3] if fish_data[3] else "-")
                    return True
                else:
                    messagebox.showerror("Ошибка", f"Рыба с ID {fish_id} не найдена")
                    return False
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректный ID")
                return False

        def load_from_id():
            if load_fish_info():
                messagebox.showinfo("Успех", "Данные загружены")

        ttk.Button(id_frame, text="Загрузить по ID", command=load_from_id).grid(row=0, column=2, padx=5, pady=5)

        def select_from_table():
            selected = self.fish_tree.selection()
            if selected:
                fish_id = self.fish_tree.item(selected[0])['values'][0]
                fish_id_var.set(str(fish_id))
                load_fish_info()
            else:
                messagebox.showwarning("Предупреждение", "Сначала выберите рыбу в таблице")

        ttk.Button(id_frame, text="Выбрать из таблицы", command=select_from_table).grid(row=1, column=0, columnspan=3,
                                                                                        pady=5)

        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)

        def confirm_delete():
            try:
                fish_id = int(fish_id_var.get())
                fish_data = FishService.get_fish_by_id(fish_id)
                if not fish_data:
                    messagebox.showerror("Ошибка", f"Рыба с ID {fish_id} не найдена")
                    return

                result = messagebox.askyesno(
                    "Подтверждение удаления",
                    f"Вы действительно хотите удалить рыбу?\n\n"
                    f"ID: {fish_id}\n"
                    f"Вид: {fish_data[1]}\n"
                    f"Цена: {fish_data[5]:.2f} руб.\n"
                    f"Статус: {fish_data[6]}\n\n"
                    f"Это действие нельзя отменить!"
                )

                if result:
                    FishService.delete_fish(fish_id)
                    messagebox.showinfo("Успех", f"Рыба с ID {fish_id} удалена")
                    dialog.destroy()
                    self.load_fish()
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректный ID")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить рыбу: {e}")

        ttk.Button(button_frame, text="Удалить", command=confirm_delete).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.LEFT, padx=10)

    # ==================== ВКЛАДКА "ТОВАРЫ" ====================
    def create_products_tab(self):
        self.products_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.products_frame, text="Товары")

        # Панель управления
        control_frame = ttk.LabelFrame(self.products_frame, text="Управление", padding=10)
        control_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(control_frame, text="Обновить список", command=self.load_products).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Добавить товар", command=self.add_product_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Редактировать", command=self.edit_product_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Удалить", command=self.delete_product_dialog).pack(side=tk.LEFT, padx=5)

        # Таблица для товаров с колонкой ID
        columns = ("ID", "Название", "Категория", "Цена", "Остаток", "Склад")
        self.products_tree = ttk.Treeview(self.products_frame, columns=columns, show="headings", height=20)

        for col in columns:
            self.products_tree.heading(col, text=col)
            if col == "ID":
                self.products_tree.column(col, width=50)
            elif col == "Название":
                self.products_tree.column(col, width=250)
            elif col == "Категория":
                self.products_tree.column(col, width=100)
            elif col == "Цена":
                self.products_tree.column(col, width=80)
            elif col == "Остаток":
                self.products_tree.column(col, width=80)
            else:
                self.products_tree.column(col, width=150)

        self.products_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Полосы прокрутки
        scroll_y = ttk.Scrollbar(self.products_frame, orient=tk.VERTICAL, command=self.products_tree.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.products_tree.configure(yscrollcommand=scroll_y.set)

        self.load_products()

    def load_products(self):
        """Загружает список товаров из БД"""
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)

        try:
            products = ProductService.get_all_products()
            for p in products:
                self.products_tree.insert("", tk.END, values=(
                    p[0],  # ID
                    p[1],  # Название
                    p[2],  # Категория
                    f"{p[3]:.2f}",  # Цена
                    p[4],  # Остаток
                    p[5] if p[5] else "-"  # Склад
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить товары: {e}")

    def get_selected_product_id(self):
        """Возвращает ID выбранного товара или None"""
        selected = self.products_tree.selection()
        if not selected:
            return None
        return self.products_tree.item(selected[0])['values'][0]

    def add_product_dialog(self):
        """Диалог добавления нового товара"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавление товара")
        dialog.geometry("450x550")
        dialog.transient(self.root)
        dialog.grab_set()

        # Загружаем склады для выпадающего списка
        warehouses = ProductService.get_warehouses()

        # Поля ввода
        ttk.Label(dialog, text="Название:").pack(pady=(10, 0))
        title_entry = ttk.Entry(dialog, width=50)
        title_entry.pack(pady=5)

        ttk.Label(dialog, text="Категория:").pack()
        category_var = tk.StringVar()
        category_combo = ttk.Combobox(dialog, textvariable=category_var, state="readonly", width=30)
        category_combo['values'] = ['Оборудование', 'Корм', 'Лекарство']
        category_combo.pack(pady=5)

        ttk.Label(dialog, text="Производитель:").pack()
        manufacturer_entry = ttk.Entry(dialog, width=50)
        manufacturer_entry.pack(pady=5)

        ttk.Label(dialog, text="Описание:").pack()
        desc_entry = tk.Text(dialog, height=4, width=50)
        desc_entry.pack(pady=5)

        ttk.Label(dialog, text="Закупочная цена (руб):").pack()
        purch_price_entry = ttk.Entry(dialog)
        purch_price_entry.pack(pady=5)

        ttk.Label(dialog, text="Цена продажи (руб):").pack()
        sell_price_entry = ttk.Entry(dialog)
        sell_price_entry.pack(pady=5)

        ttk.Label(dialog, text="Остаток (шт):").pack()
        remains_entry = ttk.Entry(dialog)
        remains_entry.pack(pady=5)

        ttk.Label(dialog, text="Срок годности (ГГГГ-ММ-ДД, опционально):").pack()
        expiration_entry = ttk.Entry(dialog)
        expiration_entry.pack(pady=5)

        ttk.Label(dialog, text="Склад:").pack()
        warehouse_var = tk.StringVar()
        warehouse_combo = ttk.Combobox(dialog, textvariable=warehouse_var, state="readonly", width=50)
        warehouse_combo['values'] = [f"{w[0]} - {w[1]}" for w in warehouses]
        warehouse_combo.pack(pady=5)

        def save():
            try:
                # Извлекаем ID склада из выбранной строки
                warehouse_id = int(warehouse_var.get().split(" - ")[0]) if warehouse_var.get() else None
                expiration = expiration_entry.get().strip() if expiration_entry.get().strip() else None

                new_id = ProductService.add_product(
                    None,  # barcode (генерируется автоматически)
                    title_entry.get(),  # название
                    category_var.get(),  # категория
                    manufacturer_entry.get(),  # производитель
                    desc_entry.get("1.0", tk.END).strip(),  # описание
                    float(purch_price_entry.get()),  # закупочная цена
                    float(sell_price_entry.get()),  # цена продажи
                    int(remains_entry.get()),  # остаток
                    expiration,  # срок годности
                    warehouse_id  # склад
                )
                messagebox.showinfo("Успех", f"Товар успешно добавлен (ID: {new_id})")
                dialog.destroy()
                self.load_products()
            except ValueError as e:
                messagebox.showerror("Ошибка", f"Некорректный ввод данных: {e}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить товар: {e}")

        ttk.Button(dialog, text="Сохранить", command=save).pack(pady=20)

        ttk.Button(dialog, text="Сохранить", command=save).pack(pady=20)

    def edit_product_dialog(self):
        """Диалог редактирования товара с возможностью ввода ID вручную"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование товара")
        dialog.geometry("450x400")
        dialog.transient(self.root)
        dialog.grab_set()

        # === Блок выбора/ввода ID ===
        id_frame = ttk.LabelFrame(dialog, text="Выбор товара", padding=10)
        id_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(id_frame, text="ID товара:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        product_id_var = tk.StringVar()
        product_id_entry = ttk.Entry(id_frame, textvariable=product_id_var, width=15)
        product_id_entry.grid(row=0, column=1, padx=5, pady=5)

        def load_product_by_id():
            """Загружает данные товара по введённому ID"""
            try:
                product_id = int(product_id_var.get())
                product_data = ProductService.get_product_by_id(product_id)
                if product_data:
                    title_var.set(product_data[2] if product_data[2] else "")
                    category_var.set(product_data[3] if product_data[3] else "")
                    manufacturer_var.set(product_data[4] if product_data[4] else "")
                    price_var.set(str(product_data[7]) if product_data[7] else "")
                    remains_var.set(str(product_data[8]) if product_data[8] else "")
                    messagebox.showinfo("Успех", f"Данные товара с ID {product_id} загружены")
                else:
                    messagebox.showerror("Ошибка", f"Товар с ID {product_id} не найден")
                    title_var.set("")
                    category_var.set("")
                    manufacturer_var.set("")
                    price_var.set("")
                    remains_var.set("")
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректный ID")

        ttk.Button(id_frame, text="Загрузить по ID", command=load_product_by_id).grid(row=0, column=2, padx=5, pady=5)

        def select_from_table():
            """Выбирает товар из текущей таблицы"""
            selected = self.products_tree.selection()
            if selected:
                product_id = self.products_tree.item(selected[0])['values'][0]
                product_id_var.set(str(product_id))
                load_product_by_id()
            else:
                messagebox.showwarning("Предупреждение", "Сначала выберите товар в таблице")

        ttk.Button(id_frame, text="Выбрать из таблицы", command=select_from_table).grid(row=1, column=0, columnspan=3,
                                                                                        pady=5)

        # === Информация о товаре ===
        info_frame = ttk.LabelFrame(dialog, text="Информация о товаре", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(info_frame, text="Название:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        title_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=title_var, state="readonly", width=40).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(info_frame, text="Категория:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        category_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=category_var, state="readonly", width=20).grid(row=1, column=1, padx=5,
                                                                                          pady=5)

        ttk.Label(info_frame, text="Производитель:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        manufacturer_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=manufacturer_var, state="readonly", width=30).grid(row=2, column=1, padx=5,
                                                                                              pady=5)

        # === Блок редактирования ===
        edit_frame = ttk.LabelFrame(dialog, text="Редактирование", padding=10)
        edit_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(edit_frame, text="Новая цена продажи (руб):").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        price_var = tk.StringVar()
        price_entry = ttk.Entry(edit_frame, textvariable=price_var, width=20)
        price_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(edit_frame, text="Новый остаток (шт):").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        remains_var = tk.StringVar()
        remains_entry = ttk.Entry(edit_frame, textvariable=remains_var, width=20)
        remains_entry.grid(row=1, column=1, padx=5, pady=5)

        # === Кнопки ===
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)

        def save():
            try:
                product_id = int(product_id_var.get())
                new_price = float(price_var.get())
                new_remains = int(remains_var.get())
                ProductService.update_product(product_id, new_price, new_remains)
                messagebox.showinfo("Успех", f"Товар с ID {product_id} успешно обновлён")
                dialog.destroy()
                self.load_products()
            except ValueError:
                messagebox.showerror("Ошибка", "Некорректный ID, цена или остаток")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось обновить товар: {e}")

        ttk.Button(button_frame, text="Сохранить изменения", command=save).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.LEFT, padx=10)

    def delete_product_dialog(self):
        """Диалог удаления товара с возможностью ввода ID вручную"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Удаление товара")
        dialog.geometry("400x350")
        dialog.transient(self.root)
        dialog.grab_set()

        # === Блок выбора/ввода ID ===
        id_frame = ttk.LabelFrame(dialog, text="Выбор товара для удаления", padding=10)
        id_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(id_frame, text="ID товара:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        product_id_var = tk.StringVar()
        product_id_entry = ttk.Entry(id_frame, textvariable=product_id_var, width=15)
        product_id_entry.grid(row=0, column=1, padx=5, pady=5)

        # Поля для отображения информации о товаре
        info_frame = ttk.LabelFrame(dialog, text="Информация о товаре", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        title_var = tk.StringVar()
        category_var = tk.StringVar()
        price_var = tk.StringVar()
        remains_var = tk.StringVar()

        ttk.Label(info_frame, text="Название:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(info_frame, textvariable=title_var, state="readonly", width=35).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(info_frame, text="Категория:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(info_frame, textvariable=category_var, state="readonly", width=20).grid(row=1, column=1, padx=5,
                                                                                          pady=5)

        ttk.Label(info_frame, text="Цена:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(info_frame, textvariable=price_var, state="readonly", width=20).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(info_frame, text="Остаток:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        ttk.Entry(info_frame, textvariable=remains_var, state="readonly", width=20).grid(row=3, column=1, padx=5,
                                                                                         pady=5)

        def load_product_info():
            try:
                product_id = int(product_id_var.get())
                product_data = ProductService.get_product_by_id(product_id)
                if product_data:
                    title_var.set(product_data[2] if product_data[2] else "-")
                    category_var.set(product_data[3] if product_data[3] else "-")
                    price_var.set(str(product_data[7]) if product_data[7] else "-")
                    remains_var.set(str(product_data[8]) if product_data[8] else "-")
                    return True
                else:
                    messagebox.showerror("Ошибка", f"Товар с ID {product_id} не найден")
                    return False
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректный ID")
                return False

        def load_from_id():
            if load_product_info():
                messagebox.showinfo("Успех", "Данные загружены")

        ttk.Button(id_frame, text="Загрузить по ID", command=load_from_id).grid(row=0, column=2, padx=5, pady=5)

        def select_from_table():
            selected = self.products_tree.selection()
            if selected:
                product_id = self.products_tree.item(selected[0])['values'][0]
                product_id_var.set(str(product_id))
                load_product_info()
            else:
                messagebox.showwarning("Предупреждение", "Сначала выберите товар в таблице")

        ttk.Button(id_frame, text="Выбрать из таблицы", command=select_from_table).grid(row=1, column=0, columnspan=3,
                                                                                        pady=5)

        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)

        def confirm_delete():
            try:
                product_id = int(product_id_var.get())
                product_data = ProductService.get_product_by_id(product_id)
                if not product_data:
                    messagebox.showerror("Ошибка", f"Товар с ID {product_id} не найден")
                    return

                result = messagebox.askyesno(
                    "Подтверждение удаления",
                    f"Вы действительно хотите удалить товар?\n\n"
                    f"ID: {product_id}\n"
                    f"Название: {product_data[2]}\n"
                    f"Категория: {product_data[3]}\n"
                    f"Цена: {product_data[7]:.2f} руб.\n"
                    f"Остаток: {product_data[8]} шт.\n\n"
                    f"Это действие нельзя отменить!"
                )

                if result:
                    ProductService.delete_product(product_id)
                    messagebox.showinfo("Успех", f"Товар с ID {product_id} удалён")
                    dialog.destroy()
                    self.load_products()
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректный ID")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить товар: {e}")

        ttk.Button(button_frame, text="Удалить", command=confirm_delete).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.LEFT, padx=10)

    # ==================== ВКЛАДКА "АНАЛИТИКА" ====================
    def create_analytics_tab(self):
        self.analytics_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analytics_frame, text="Аналитика")

        # Топ продаваемых видов
        top_frame = ttk.LabelFrame(self.analytics_frame, text="Топ продаваемых видов рыб", padding=10)
        top_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(top_frame, text="Количество дней:").pack(side=tk.LEFT, padx=5)
        self.top_days_entry = ttk.Entry(top_frame, width=10)
        self.top_days_entry.pack(side=tk.LEFT, padx=5)
        self.top_days_entry.insert(0, "30")

        ttk.Label(top_frame, text="Количество видов:").pack(side=tk.LEFT, padx=5)
        self.top_limit_entry = ttk.Entry(top_frame, width=10)
        self.top_limit_entry.pack(side=tk.LEFT, padx=5)
        self.top_limit_entry.insert(0, "5")

        ttk.Button(top_frame, text="Показать", command=self.show_top_species).pack(side=tk.LEFT, padx=20)

        # Таблица для топа
        top_columns = ("Вид", "Продано шт.", "Выручка")
        self.top_tree = ttk.Treeview(self.analytics_frame, columns=top_columns, show="headings", height=8)
        for col in top_columns:
            self.top_tree.heading(col, text=col)
            self.top_tree.column(col, width=200)
        self.top_tree.pack(fill=tk.X, padx=10, pady=10)

        # Статус запасов
        stock_frame = ttk.LabelFrame(self.analytics_frame, text="Статус запасов товаров", padding=10)
        stock_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(stock_frame, text="Категория:").pack(side=tk.LEFT, padx=5)
        self.stock_category_var = tk.StringVar()
        self.stock_category_combo = ttk.Combobox(stock_frame, textvariable=self.stock_category_var, state="readonly",
                                                 width=15)
        self.stock_category_combo['values'] = ['Оборудование', 'Корм', 'Лекарство']
        self.stock_category_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(stock_frame, text="Макс. остаток:").pack(side=tk.LEFT, padx=5)
        self.stock_remains_entry = ttk.Entry(stock_frame, width=10)
        self.stock_remains_entry.pack(side=tk.LEFT, padx=5)
        self.stock_remains_entry.insert(0, "10")

        ttk.Button(stock_frame, text="Показать", command=self.show_stock_status).pack(side=tk.LEFT, padx=20)

        # Таблица для статуса запасов
        stock_columns = ("Товар", "Категория", "Остаток", "Цена", "Склад", "Статус")
        self.stock_tree = ttk.Treeview(self.analytics_frame, columns=stock_columns, show="headings", height=8)
        for col in stock_columns:
            self.stock_tree.heading(col, text=col)
            self.stock_tree.column(col, width=140)
        self.stock_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def show_top_species(self):
        for item in self.top_tree.get_children():
            self.top_tree.delete(item)

        try:
            days = int(self.top_days_entry.get())
            limit = int(self.top_limit_entry.get())
            results = AnalyticsService.top_selling_species(days, limit)
            for r in results:
                self.top_tree.insert("", tk.END, values=(r[0], r[1], f"{r[2]:.2f}"))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")

    def show_stock_status(self):
        for item in self.stock_tree.get_children():
            self.stock_tree.delete(item)

        try:
            category = self.stock_category_var.get()
            max_remains = int(self.stock_remains_entry.get())
            if not category:
                messagebox.showwarning("Предупреждение", "Выберите категорию")
                return
            results = AnalyticsService.product_stock_status(category, max_remains)
            for r in results:
                self.stock_tree.insert("", tk.END, values=r)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")


def run_gui():
    root = tk.Tk()
    app = FishShopApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_gui()