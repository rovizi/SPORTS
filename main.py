# -*- coding: utf-8 -*-

# -*- coding: utf-8 -*-

from typing import Optional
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


def _validar_competicao(sport_name: str) -> str:
    slug = sport_name.strip().lower()
    if slug not in COMPETICOES_VALIDAS:
        raise HTTPException(
            status_code=400,
            detail=f"Competição inválida. Escolha entre: {', '.join(COMPETICOES_VALIDAS)}",
        )
    return slug


@app.get("/")
def read_root():
    return {
        "message": "API rodando com sucesso!",
        "endpoints_disponiveis": [f"/sports/{comp}" for comp in COMPETICOES_VALIDAS]
        + [f"/{comp}/partidas" for comp in COMPETICOES_VALIDAS],
    }


@app.get("/sports/{sport_name}", response_model=SportResponse)
def get_sports_data(sport_name: str):
    slug = _validar_competicao(sport_name)
    raw_games = SportsService.fetch_sport_data(slug)
    games = [GameItem(**game) for game in raw_games]
    return SportResponse(sport=slug, games=games)


@app.get("/{sport_name}/partidas")
def get_partidas(sport_name: str, aba: Optional[str] = None):
    slug = _validar_competicao(sport_name)
    if slug == "libertadores":
        dados = SportsService.obter_libertadores(aba=aba)
    else:
        dados = SportsService.listar_jogos(sport=slug, aba=aba)

    return {
        "competicao": dados.get("campeonato", slug),
        "competicao_slug": slug,
        "temporada": dados.get("temporada", 2027),
        "atualizado_em": dados.get("atualizado_em"),
        "clubes": dados.get("clubes", {}),
        "partidas": dados.get("jogos", []),
        "total_partidas": len(dados.get("jogos", [])),
    }
