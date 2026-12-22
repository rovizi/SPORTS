# -*- coding: utf-8 -*-

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import GameItem, SportResponse
from services import SportsService

app = FastAPI(
    title="API de Esportes - Competições de Futebol",
    description="API para consulta de jogos e competições (Libertadores / Pré-Libertadores 2027, Mundial de Clubes, Copa Sul-Americana e Copa do Brasil).",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

COMPETICOES_VALIDAS = [
    "mundial-de-clubes",
    "libertadores",
    "copa-sul-americana",
    "copa-do-brasil",
]


@app.get("/")
def read_root():
    return {
        "message": "API rodando com sucesso!",
        "endpoints_disponiveis": [f"/sports/{comp}" for comp in COMPETICOES_VALIDAS],
    }


@app.get("/sports/{sport_name}", response_model=SportResponse)
def get_sports_data(sport_name: str):
    slug = sport_name.strip().lower()

    if slug not in COMPETICOES_VALIDAS:
        raise HTTPException(
            status_code=400,
            detail=f"Competição inválida. Escolha entre: {', '.join(COMPETICOES_VALIDAS)}",
        )

    raw_games = SportsService.fetch_sport_data(slug)
    games = [GameItem(**game) for game in raw_games]

    return SportResponse(sport=slug, games=games)
