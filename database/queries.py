class Queries:
    # FISH CRUD
    GET_ALL_FISH = """
        SELECT f.id_fish, fs.pop_name, f.sell_price, f.status, a.title as aquarium_name
        FROM fish f
        JOIN fish_species fs ON f.id_spec = fs.id_spec
        LEFT JOIN aquariums a ON f.id_aquarium = a.id_aquarium
        ORDER BY f.id_fish
    """

    GET_FISH_BY_ID = """
        SELECT f.id_fish, f.id_spec, f.id_aquarium, f.entry_date, 
               f.purch_price, f.sell_price, f.status, f.sell_date
        FROM fish f
        WHERE f.id_fish = %s
    """

    INSERT_FISH = """
        INSERT INTO fish (id_spec, id_aquarium, entry_date, purch_price, sell_price, status)
        VALUES (%s, %s, CURRENT_DATE, %s, %s, 'На карантине')
        RETURNING id_fish
    """

    UPDATE_FISH = """
        UPDATE fish 
        SET sell_price = %s, status = %s
        WHERE id_fish = %s
    """

    DELETE_FISH = """
        DELETE FROM fish WHERE id_fish = %s
    """

    # PRODUCTS CRUD
    GET_ALL_PRODUCTS = """
        SELECT p.id_product, p.title, p.category, p.sell_price, p.remains, w.title as warehouse_name
        FROM products p
        LEFT JOIN warehouses w ON p.id_warehouse = w.id_warehouse
        ORDER BY p.id_product
    """

    GET_PRODUCT_BY_ID = """
        SELECT * FROM products WHERE id_product = %s
    """

    INSERT_PRODUCT = """
        INSERT INTO products (barcode, title, category, manufacturer, description, 
                              purch_price, sell_price, remains, expiration_date, id_warehouse)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id_product
    """

    UPDATE_PRODUCT = """
        UPDATE products 
        SET sell_price = %s, remains = %s
        WHERE id_product = %s
    """

    DELETE_PRODUCT = """
        DELETE FROM products WHERE id_product = %s
    """

    # ANALYTICS
    TOP_SELLING_SPECIES = """
        SELECT fs.pop_name, COUNT(ri.id_receipt_item) as sold_count, SUM(ri.sell_price) as total_revenue
        FROM receipt_items ri
        JOIN fish f ON ri.id_fish = f.id_fish
        JOIN fish_species fs ON f.id_spec = fs.id_spec
        WHERE ri.item_type = 'Рыба'
          AND ri.created_at >= CURRENT_DATE - INTERVAL '%s days'
        GROUP BY fs.id_spec
        ORDER BY sold_count DESC
        LIMIT %s
    """

    PRODUCT_STOCK_STATUS = """
        SELECT p.title, p.category, p.remains, p.sell_price, w.title as warehouse_name,
               CASE 
                   WHEN p.remains = 0 THEN 'Нет в наличии'
                   WHEN p.remains < 10 THEN 'Мало'
                   WHEN p.remains < 50 THEN 'Достаточно'
                   ELSE 'Много'
               END as stock_status
        FROM products p
        LEFT JOIN warehouses w ON p.id_warehouse = w.id_warehouse
        WHERE p.category = %s AND p.remains < %s
        ORDER BY p.remains
    """

    # Справочные данные
    GET_FISH_SPECIES = "SELECT id_spec, pop_name FROM fish_species ORDER BY pop_name"
    GET_AQUARIUMS = "SELECT id_aquarium, title FROM aquariums ORDER BY title"
    GET_WAREHOUSES = "SELECT id_warehouse, title FROM warehouses ORDER BY title"