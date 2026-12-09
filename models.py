# -*- coding: utf-8 -*-

"""
models.py - Schemas Pydantic da API Esportes
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict


class GoalItem(BaseModel):
    model_config = ConfigDict(extra="allow")

    ordem: Optional[int] = None
    lado: Optional[str] = None
    time: Optional[str] = None
    team: Optional[str] = None
    escudo: Optional[str] = None
    jogador: Optional[str] = None
    player: Optional[str] = None
    minuto: Optional[str] = None
    minute: Optional[str] = None
    periodo: Optional[str] = None
    tipo: Optional[str] = "Normal"
    descricao: Optional[str] = None


class GameItem(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    campeonato: Optional[str] = None
    competicao_slug: Optional[str] = None
    fonte_dados: Optional[str] = None
    atualizado_em: Optional[str] = None
    intervalo_polling_segundos: Optional[int] = 10

    name: str
    match_label: Optional[str] = None
    home_team: Optional[str] = None
    away_team: Optional[str] = None
    home_logo: Optional[str] = None
    away_logo: Optional[str] = None
    escudo_mandante: Optional[str] = None
    escudo_visitante: Optional[str] = None

    local: Optional[str] = None
    venue: Optional[str] = None
    city: Optional[str] = None
    data: Optional[str] = None
    horario: Optional[str] = None
    dia_relativo: Optional[str] = None
    rotulo_dia: Optional[str] = None
    texto_chamada: Optional[str] = None
    data_horario_formatado: Optional[str] = None
    date: str

    aba: Optional[str] = None
    status: str
    estado_partida: Optional[str] = None
    periodo: Optional[str] = None
    tempo_jogo: Optional[str] = None
    cronometro: Optional[str] = None
    acrescimos: Optional[int] = 0
    mensagem_topo: Optional[str] = None
    descricao_status: Optional[str] = None

    cor_status: Optional[str] = None
    cor: Optional[str] = None
    badge_color: Optional[str] = None
    cor_hex: Optional[str] = None

    ao_vivo: Optional[bool] = False
    encerrado: Optional[bool] = False
    exibicao_centro: Optional[str] = None

    placar: Optional[str] = None
    home_score: Optional[int] = 0
    away_score: Optional[int] = 0
    total_gols: Optional[int] = 0
    gols: Optional[List[Dict[str, Any]]] = []
    goals: Optional[List[Dict[str, Any]]] = []
    gols_mandante: Optional[List[Dict[str, Any]]] = []
    gols_visitante: Optional[List[Dict[str, Any]]] = []
    resumo_gols: Optional[str] = None

    details: Optional[str] = None


class SportResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    sport: str
    games: List[GameItem]
