# main.py
from fastapi import FastAPI, HTTPException
from models import SportResponse, GameItem
from services import SportsService

app = FastAPI(
    title="API de Esportes Reais",
    description="API para consulta de jogos de Basquete, Golfe, Tênis e Vôlei com dados integrados.",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {
        "message": "API rodando com sucesso!",
        "endpoints_disponiveis": ["/sports/basketball", "/sports/golf", "/sports/tennis", "/sports/volleyball"]
    }

@app.get("/sports/{sport_name}", response_model=SportResponse)
def get_sports_data(sport_name: str):
    valid_sports = ["basketball", "golf", "tennis", "volleyball"]
    
    if sport_name.lower() not in valid_sports:
        raise HTTPException(
            status_code=400, 
            detail=f"Esporte inválido. Escolha entre: {', '.join(valid_sports)}"
        )
    
    raw_games = SportsService.fetch_sport_data(sport_name)
    games = [GameItem(**game) for game in raw_games]
    
    return SportResponse(sport=sport_name.lower(), games=games)