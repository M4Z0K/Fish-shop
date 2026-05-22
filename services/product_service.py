from database.connection import db
from database.queries import Queries


class ProductService:

    @staticmethod
    def get_all_products():
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.GET_ALL_PRODUCTS)
                return cur.fetchall()
        finally:
            db.disconnect(conn)

    @staticmethod
    def get_product_by_id(product_id):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.GET_PRODUCT_BY_ID, (product_id,))
                return cur.fetchone()
        finally:
            db.disconnect(conn)

    @staticmethod
    def add_product(barcode, title, category, manufacturer, description,
                    purch_price, sell_price, remains, expiration_date, id_warehouse):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.INSERT_PRODUCT, (
                    barcode, title, category, manufacturer, description,
                    purch_price, sell_price, remains, expiration_date, id_warehouse
                ))
                conn.commit()
                return cur.fetchone()[0]
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            db.disconnect(conn)

    @staticmethod
    def update_product(product_id, sell_price, remains):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.UPDATE_PRODUCT, (sell_price, remains, product_id))
                conn.commit()
                return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            db.disconnect(conn)

    @staticmethod
    def delete_product(product_id):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.DELETE_PRODUCT, (product_id,))
                conn.commit()
                return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            db.disconnect(conn)

    @staticmethod
    def get_warehouses():
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.GET_WAREHOUSES)
                return cur.fetchall()
        finally:
            db.disconnect(conn)