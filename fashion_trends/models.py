from typing import List, Optional
from pydantic import BaseModel


class ColorTrend(BaseModel):
    name: str
    pantone_code: Optional[str]
    hex_value: Optional[str]


class FabricTrend(BaseModel):
    material: str
    texture: Optional[str]
    sustainable: bool


class FashionTrend(BaseModel):
    season: str
    year: int
    theme: str
    colors: List[ColorTrend]
    fabrics: List[FabricTrend]
    prints: List[str]
    silhouettes: List[str]
    key_pieces: List[str]
    details_trims: List[str]
    accessories: List[str]
    cultural_drivers: List[str]
    suggested_searches: List[str]

    # --- ADDED THIS NEW FIELD ---
    influential_models: List[str]  # Names of models associated with the trend
