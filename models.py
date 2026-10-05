# models.py
from pydantic import BaseModel
from typing import List, Optional

class GameItem(BaseModel):
    id: str
    name: str
    date: str
    status: str
    details: Optional[str] = None

class SportResponse(BaseModel):
    sport: str
    games: List[GameItem]