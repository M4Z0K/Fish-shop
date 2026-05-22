from database.connection import db
from database.queries import Queries


class FishService:

    @staticmethod
    def get_all_fish():
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.GET_ALL_FISH)
                return cur.fetchall()
        finally:
            db.disconnect(conn)

    @staticmethod
    def get_fish_by_id(fish_id):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.GET_FISH_BY_ID, (fish_id,))
                return cur.fetchone()
        finally:
            db.disconnect(conn)

    @staticmethod
    def add_fish(id_spec, id_aquarium, purch_price, sell_price):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.INSERT_FISH, (id_spec, id_aquarium, purch_price, sell_price))
                conn.commit()
                return cur.fetchone()[0]
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            db.disconnect(conn)

    @staticmethod
    def update_fish(fish_id, sell_price, status):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.UPDATE_FISH, (sell_price, status, fish_id))
                conn.commit()
                return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            db.disconnect(conn)

    @staticmethod
    def delete_fish(fish_id):
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.DELETE_FISH, (fish_id,))
                conn.commit()
                return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            db.disconnect(conn)

    @staticmethod
    def get_fish_species():
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.GET_FISH_SPECIES)
                return cur.fetchall()
        finally:
            db.disconnect(conn)

    @staticmethod
    def get_aquariums():
        conn = db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(Queries.GET_AQUARIUMS)
                return cur.fetchall()
        finally:
            db.disconnect(conn)