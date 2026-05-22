from database.connection import db
from database.queries import Queries


class AnalyticsService:

    @staticmethod
    def top_selling_species(days, limit):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.TOP_SELLING_SPECIES, (days, limit))
                return cur.fetchall()
        finally:
            db.disconnect(conn)

    @staticmethod
    def product_stock_status(category, max_remains):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.PRODUCT_STOCK_STATUS, (category, max_remains))
                return cur.fetchall()
        finally:
            db.disconnect(conn)