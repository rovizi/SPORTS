# models.py
from pydantic import BaseModel
from typing import List, Optional

class GameItem(BaseModel):
    id: str
    name: str
    home_team: Optional[str] = None
    away_team: Optional[str] = None
    date: str
    status: str
    details: Optional[str] = None

class SportResponse(BaseModel):
    sport: str
    games: List[GameItem]
