from dataclasses import dataclass
from typing import Optional

@dataclass
class Fish:
    id_fish: Optional[int]
    id_spec: int
    species_name: str
    id_aquarium: Optional[int]
    aquarium_name: str
    purch_price: float
    sell_price: float
    status: str
    entry_date: str

@dataclass
class Product:
    id_product: Optional[int]
    title: str
    category: str
    manufacturer: str
    purch_price: float
    sell_price: float
    remains: int
    warehouse_name: str