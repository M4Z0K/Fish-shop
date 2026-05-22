import os
import sys
from services.fish_service import FishService
from services.product_service import ProductService
from services.analytics_service import AnalyticsService


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_table(headers, rows):
    if not rows:
        print("Нет данных")
        return

    # Расчет ширины колонок
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(col_widths):
                col_widths[i] = max(col_widths[i], len(str(cell)) if cell else 4)

    # Печать заголовков
    separator = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"
    header_line = "|" + "|".join(f" {headers[i]:<{col_widths[i]}} " for i in range(len(headers))) + "|"

    print(separator)
    print(header_line)
    print(separator)

    # Печать данных
    for row in rows:
        data_line = "|"
        for i, cell in enumerate(row):
            if i < len(col_widths):
                cell_str = str(cell) if cell is not None else ""
                data_line += f" {cell_str:<{col_widths[i]}} |"
        print(data_line)
    print(separator)


def menu_fish():
    while True:
        clear_screen()
        print_header("УПРАВЛЕНИЕ РЫБАМИ")
        print("\n1. Показать всех рыб")
        print("2. Добавить рыбу")
        print("3. Редактировать рыбу")
        print("4. Удалить рыбу")
        print("5. Назад")

        choice = input("\nВыберите действие: ").strip()

        if choice == '1':
            clear_screen()
            print_header("СПИСОК РЫБ")
            fish_list = FishService.get_all_fish()
            headers = ["ID", "Вид", "Цена", "Статус", "Аквариум"]
            rows = [(f[0], f[1], f[2], f[3], f[4] if f[4] else "-") for f in fish_list]
            print_table(headers, rows)
            input("\nНажмите Enter для продолжения...")

        elif choice == '2':
            clear_screen()
            print_header("ДОБАВЛЕНИЕ РЫБЫ")

            # Выбор вида
            species = FishService.get_fish_species()
            print("\nВиды рыб:")
            for s in species:
                print(f"  {s[0]}. {s[1]}")
            id_spec = int(input("Выберите ID вида: "))

            # Выбор аквариума
            aquariums = FishService.get_aquariums()
            print("\nАквариумы:")
            for a in aquariums:
                print(f"  {a[0]}. {a[1]}")
            id_aquarium = int(input("Выберите ID аквариума: "))

            purch_price = float(input("Закупочная цена: "))
            sell_price = float(input("Цена продажи: "))

            try:
                new_id = FishService.add_fish(id_spec, id_aquarium, purch_price, sell_price)
                print(f"\n✅ Рыба успешно добавлена (ID: {new_id})")
            except Exception as e:
                print(f"\n❌ Ошибка: {e}")
            input("\nНажмите Enter для продолжения...")

        elif choice == '3':
            clear_screen()
            print_header("РЕДАКТИРОВАНИЕ РЫБЫ")
            fish_id = int(input("Введите ID рыбы: "))

            fish_data = FishService.get_fish_by_id(fish_id)
            if not fish_data:
                print("❌ Рыба не найдена")
            else:
                print(f"\nТекущие данные:")
                print(f"  Вид: {fish_data[1]}")
                print(f"  Цена: {fish_data[5]}")
                print(f"  Статус: {fish_data[6]}")

                new_price = float(input("\nНовая цена продажи: "))
                new_status = input("Новый статус (На карантине/В продаже/Продан/Утилизирован): ").strip()

                try:
                    FishService.update_fish(fish_id, new_price, new_status)
                    print("\n✅ Рыба успешно обновлена")
                except Exception as e:
                    print(f"\n❌ Ошибка: {e}")
            input("\nНажмите Enter для продолжения...")

        elif choice == '4':
            clear_screen()
            print_header("УДАЛЕНИЕ РЫБЫ")
            fish_id = int(input("Введите ID рыбы: "))

            try:
                FishService.delete_fish(fish_id)
                print("\n✅ Рыба успешно удалена")
            except Exception as e:
                print(f"\n❌ Ошибка: {e}")
            input("\nНажмите Enter для продолжения...")

        elif choice == '5':
            break


def menu_products():
    while True:
        clear_screen()
        print_header("УПРАВЛЕНИЕ ТОВАРАМИ")
        print("\n1. Показать все товары")
        print("2. Добавить товар")
        print("3. Редактировать товар")
        print("4. Удалить товар")
        print("5. Назад")

        choice = input("\nВыберите действие: ").strip()

        if choice == '1':
            clear_screen()
            print_header("СПИСОК ТОВАРОВ")
            products = ProductService.get_all_products()
            headers = ["ID", "Название", "Категория", "Цена", "Остаток", "Склад"]
            rows = [(p[0], p[1], p[2], p[3], p[4], p[5] if p[5] else "-") for p in products]
            print_table(headers, rows)
            input("\nНажмите Enter для продолжения...")

        elif choice == '2':
            clear_screen()
            print_header("ДОБАВЛЕНИЕ ТОВАРА")

            title = input("Название товара: ")
            category = input("Категория (Оборудование/Корм/Лекарство): ").strip()
            manufacturer = input("Производитель: ")
            description = input("Описание: ")
            purch_price = float(input("Закупочная цена: "))
            sell_price = float(input("Цена продажи: "))
            remains = int(input("Остаток: "))
            expiration_date = input("Срок годности (ГГГГ-ММ-ДД, оставьте пустым если нет): ").strip()
            if not expiration_date:
                expiration_date = None

            warehouses = ProductService.get_warehouses()
            print("\nСклады:")
            for w in warehouses:
                print(f"  {w[0]}. {w[1]}")
            id_warehouse = int(input("Выберите ID склада: "))

            try:
                new_id = ProductService.add_product(
                    None, title, category, manufacturer, description,
                    purch_price, sell_price, remains, expiration_date, id_warehouse
                )
                print(f"\n✅ Товар успешно добавлен (ID: {new_id})")
            except Exception as e:
                print(f"\n❌ Ошибка: {e}")
            input("\nНажмите Enter для продолжения...")

        elif choice == '3':
            clear_screen()
            print_header("РЕДАКТИРОВАНИЕ ТОВАРА")
            product_id = int(input("Введите ID товара: "))

            product_data = ProductService.get_product_by_id(product_id)
            if not product_data:
                print("❌ Товар не найден")
            else:
                print(f"\nТекущие данные:")
                print(f"  Название: {product_data[2]}")
                print(f"  Цена: {product_data[7]}")
                print(f"  Остаток: {product_data[8]}")

                new_price = float(input("\nНовая цена продажи: "))
                new_remains = int(input("Новый остаток: "))

                try:
                    ProductService.update_product(product_id, new_price, new_remains)
                    print("\n✅ Товар успешно обновлён")
                except Exception as e:
                    print(f"\n❌ Ошибка: {e}")
            input("\nНажмите Enter для продолжения...")

        elif choice == '4':
            clear_screen()
            print_header("УДАЛЕНИЕ ТОВАРА")
            product_id = int(input("Введите ID товара: "))

            try:
                ProductService.delete_product(product_id)
                print("\n✅ Товар успешно удалён")
            except Exception as e:
                print(f"\n❌ Ошибка: {e}")
            input("\nНажмите Enter для продолжения...")

        elif choice == '5':
            break


def menu_analytics():
    while True:
        clear_screen()
        print_header("АНАЛИТИЧЕСКИЕ ОТЧЁТЫ")
        print("\n1. Топ продаваемых видов рыб")
        print("2. Статус запасов товаров по категориям")
        print("3. Назад")

        choice = input("\nВыберите действие: ").strip()

        if choice == '1':
            clear_screen()
            print_header("ТОП ПРОДАВАЕМЫХ ВИДОВ РЫБ")
            days = int(input("За сколько дней (например, 30): "))
            limit = int(input("Сколько видов показать: "))

            results = AnalyticsService.top_selling_species(days, limit)

            if not results:
                print("Нет данных за указанный период")
            else:
                headers = ["Вид рыбы", "Продано шт.", "Выручка"]
                rows = [(r[0], r[1], f"{r[2]:.2f}") for r in results]
                print_table(headers, rows)
            input("\nНажмите Enter для продолжения...")

        elif choice == '2':
            clear_screen()
            print_header("СТАТУС ЗАПАСОВ ТОВАРОВ")
            print("\nКатегории: Оборудование, Корм, Лекарство")
            category = input("Выберите категорию: ").strip()
            max_remains = int(input("Максимальный остаток для анализа: "))

            results = AnalyticsService.product_stock_status(category, max_remains)

            if not results:
                print("Нет товаров, соответствующих критериям")
            else:
                headers = ["Товар", "Категория", "Остаток", "Цена", "Склад", "Статус"]
                rows = [(r[0], r[1], r[2], f"{r[3]:.2f}", r[4] if r[4] else "-", r[5]) for r in results]
                print_table(headers, rows)
            input("\nНажмите Enter для продолжения...")

        elif choice == '3':
            break


def main():
    while True:
        clear_screen()
        print_header("МАГАЗИН АКВАРИУМНЫХ РЫБОК")
        print("\n1. Управление рыбами")
        print("2. Управление товарами")
        print("3. Аналитические отчёты")
        print("4. Выход")

        choice = input("\nВыберите раздел: ").strip()

        if choice == '1':
            menu_fish()
        elif choice == '2':
            menu_products()
        elif choice == '3':
            menu_analytics()
        elif choice == '4':
            print("\nДо свидания!")
            sys.exit(0)


if __name__ == "__main__":
    main()