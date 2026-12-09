# -*- coding: utf-8 -*-

"""
services.py - API Esportes
Consulta fonte de dados em tempo real (ESPN Scoreboard) para o Mundial de Clubes
(Palmeiras vs Toluca - 09/12/2026 às 14:00 BRT, Estádio Jassim Bin Hamad - Doha, Catar).
Regras:
- Atualiza em tempo real (cache curto de 8s para suportar consultas a cada 10s).
- Permanece na aba "ao_vivo" até o encerramento (sem aba "Intervalo").
- 1º tempo: 0' a 45' + acréscimos -> verde (#22c55e)
- Intervalo: permanece em "ao_vivo" com destaque "Intervalo" -> amarelo (#eab308)
- 2º tempo: 45' a 90' + acréscimos -> verde (#22c55e)
- Encerrado: vai para "encerrados" -> gelo (#e2e8f0)
"""

from datetime import datetime, timedelta
import time
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo
import requests
from config import SPORTS_ENDPOINTS

TZ_SAO_PAULO = ZoneInfo("America/Sao_Paulo")
ANTECEDENCIA_AO_VIVO = timedelta(minutes=10)

# Fontes públicas em tempo real da ESPN
ESPN_MUNDIAL_URLS = [
    "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.cwc/scoreboard",
    "https://site.api.espn.com/apis/site/v2/sports/soccer/all/scoreboard",
]

# Cache curto de 8 segundos para suportar polling do front-end a cada 10 segundos
CACHE_TTL_SEGUNDOS = 8
_CACHE_MUNDIAL: Dict[str, Any] = {"timestamp": 0.0, "data": None}

# Horário da partida: 09/12/2026 às 14:00 BRT
INICIO_PALMEIRAS_TOLUCA = "2026-12-09T14:00:00-03:00"
MINUTOS_1T = 45
ACRESCIMOS_1T = 2
DURACAO_INTERVALO_MIN = 15
MINUTOS_2T = 45
ACRESCIMOS_2T = 5

# Placar fallback caso a fonte externa oscile momentaneamente
PLACAR_FALLBACK_HOME = 1
PLACAR_FALLBACK_AWAY = 1

INTERVALO_MANUAL: Optional[bool] = None
ENCERRADO_MANUAL: bool = False

ESCUDOS_CLUBES: Dict[str, str] = {
    "Palmeiras": "https://a.espncdn.com/i/teamlogos/soccer/500/2029.png",
    "Toluca": "https://a.espncdn.com/i/teamlogos/soccer/500/212.png",
}

ESCUDOS_FALLBACK: Dict[str, str] = {
    "Palmeiras": "https://i.postimg.cc/64CsgfyW",
    "Toluca": "https://i.postimg.cc/TwZxfKcX/images-(1).png",
}

CORES_STATUS: Dict[str, Dict[str, str]] = {
    "verde": {
        "cor_status": "verde",
        "cor": "verde",
        "badge_color": "green",
        "cor_hex": "#22c55e",
    },
    "amarelo": {
        "cor_status": "amarelo",
        "cor": "amarelo",
        "badge_color": "yellow",
        "cor_hex": "#eab308",
    },
    "gelo": {
        "cor_status": "gelo",
        "cor": "gelo",
        "badge_color": "ice",
        "cor_hex": "#e2e8f0",
    },
    "neutro": {
        "cor_status": "neutro",
        "cor": "padrao",
        "badge_color": "slate",
        "cor_hex": "#64748b",
    },
}

COMPETICOES_2027_ENGATILHADAS: Dict[str, Dict[str, Any]] = {
    "copa-do-brasil": {"nome": "Copa do Brasil", "temporada": 2027, "ativo": False, "jogos": []},
    "libertadores": {"nome": "Libertadores", "temporada": 2027, "ativo": False, "jogos": []},
    "copa-sul-americana": {"nome": "Copa Sul-Americana", "temporada": 2027, "ativo": False, "jogos": []},
}


def _normalizar_slug_competicao(sport: str) -> str:
    chave = (sport or "").strip().lower()
    aliases = {
        "mundial": "mundial-de-clubes",
        "mundial de clubes": "mundial-de-clubes",
        "mundial-de-clubes": "mundial-de-clubes",
        "copa do brasil": "copa-do-brasil",
        "copa-do-brasil": "copa-do-brasil",
        "sul-americana": "copa-sul-americana",
        "sul americana": "copa-sul-americana",
        "copa sul-americana": "copa-sul-americana",
        "copa-sul-americana": "copa-sul-americana",
        "libertadores": "libertadores",
        "copa libertadores": "libertadores",
    }
    return aliases.get(chave, chave)


def _resolver_escudo(
    time_nome: str,
    logo_espn: Optional[str] = None,
    logos_dinamicos: Optional[Dict[str, str]] = None,
) -> str:
    chave = (time_nome or "").strip()
    if logos_dinamicos and chave in logos_dinamicos and logos_dinamicos[chave]:
        return logos_dinamicos[chave]
    if chave in ESCUDOS_CLUBES and ESCUDOS_CLUBES[chave]:
        return ESCUDOS_CLUBES[chave]
    if "palmeiras" in chave.lower():
        return (logos_dinamicos or {}).get("Palmeiras") or ESCUDOS_CLUBES["Palmeiras"]
    if "toluca" in chave.lower():
        return (logos_dinamicos or {}).get("Toluca") or ESCUDOS_CLUBES["Toluca"]
    if logo_espn:
        return logo_espn
    if chave in ESCUDOS_FALLBACK:
        return ESCUDOS_FALLBACK[chave]
    return ""


def _resolver_dia_relativo(inicio_dt: datetime, agora: datetime) -> Dict[str, str]:
    diferenca_dias = (inicio_dt.date() - agora.date()).days
    if diferenca_dias == 0:
        return {"dia_relativo": "hoje", "rotulo_dia": "Hoje", "texto_chamada": f"Hoje às {inicio_dt.strftime('%H:%M')}"}
    if diferenca_dias == 1:
        return {"dia_relativo": "amanha", "rotulo_dia": "Amanhã", "texto_chamada": f"Amanhã às {inicio_dt.strftime('%H:%M')}"}
    if diferenca_dias == -1:
        return {"dia_relativo": "ontem", "rotulo_dia": "Ontem", "texto_chamada": f"Ontem às {inicio_dt.strftime('%H:%M')}"}
    data_formatada = inicio_dt.strftime("%d/%m/%Y")
    return {"dia_relativo": "outra_data", "rotulo_dia": data_formatada, "texto_chamada": f"{data_formatada} às {inicio_dt.strftime('%H:%M')}"}


def _formatar_relogio_tempo(minuto_base: int, minuto_limite: int, mins_decorridos: int, segs: int) -> str:
    minuto_atual = minuto_base + mins_decorridos
    if minuto_atual <= minuto_limite:
        return f"{minuto_atual:02d}:{segs:02d}"
    acrescimo = minuto_atual - minuto_limite
    return f"{minuto_limite}+{acrescimo}' ({segs:02d}s)"


def _processar_gols(
    gols_brutos: List[Dict[str, str]],
    home_team: str,
    away_team: str,
    home_score: int,
    away_score: int,
    logos_dinamicos: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    lista_formatada: List[Dict[str, Any]] = []
    lista_home: List[Dict[str, Any]] = []
    lista_away: List[Dict[str, Any]] = []

    for indice, gol in enumerate(gols_brutos, start=1):
        time_gol = (gol.get("time") or "").strip()
        jogador = (gol.get("jogador") or "Gol").strip()
        minuto = str(gol.get("minuto") or "").strip()
        tipo = (gol.get("tipo") or "Normal").strip()

        lado = "home" if "palmeiras" in time_gol.lower() or time_gol.lower() == home_team.lower() else "away"
        time_normalizado = home_team if lado == "home" else away_team
        escudo_gol = _resolver_escudo(time_normalizado, logos_dinamicos=logos_dinamicos)

        descricao_gol = f"{jogador} ({minuto})" if minuto else jogador
        item_gol = {
            "ordem": indice,
            "lado": lado,
            "time": time_normalizado,
            "team": time_normalizado,
            "escudo": escudo_gol,
            "jogador": jogador,
            "player": jogador,
            "minuto": minuto,
            "minute": minuto,
            "tipo": tipo,
            "descricao": f"{time_normalizado}: {descricao_gol}",
        }
        lista_formatada.append(item_gol)
        if lado == "home":
            lista_home.append(item_gol)
        else:
            lista_away.append(item_gol)

    placar_final = f"{home_score} x {away_score}"
    resumo_gols = " • ".join(item["descricao"] for item in lista_formatada) if lista_formatada else f"Placar atual: {placar_final}"

    return {
        "placar": placar_final,
        "home_score": home_score,
        "away_score": away_score,
        "total_gols": max(len(lista_formatada), home_score + away_score),
        "gols": lista_formatada,
        "goals": lista_formatada,
        "gols_mandante": lista_home,
        "gols_visitante": lista_away,
        "resumo_gols": resumo_gols,
    }


def _consultar_fonte_ao_vivo_palmeiras_toluca() -> Optional[Dict[str, Any]]:
    """Consulta a fonte externa da ESPN para buscar placar, cronômetro, status, escudos e gols ao vivo."""
    for url in ESPN_MUNDIAL_URLS:
        try:
            resp = requests.get(url, params={"dates": "20261209"}, timeout=6)
            if resp.status_code != 200:
                continue
            payload = resp.json()
            for event in payload.get("events", []):
                nome_evento = (event.get("name") or "").lower()
                if "palmeiras" in nome_evento and "toluca" in nome_evento:
                    competitions = event.get("competitions", [{}])
                    comp_data = competitions[0] if competitions else {}
                    competitors = comp_data.get("competitors", [])

                    home_score = PLACAR_FALLBACK_HOME
                    away_score = PLACAR_FALLBACK_AWAY
                    id_to_team: Dict[str, str] = {}
                    logos_dinamicos: Dict[str, str] = {}

                    for c in competitors:
                        team_obj = c.get("team", {})
                        t_name = team_obj.get("displayName", "")
                        t_id = str(team_obj.get("id", ""))
                        score_raw = str(c.get("score") or "")
                        espn_logo = team_obj.get("logo") or ""

                        if "palmeiras" in t_name.lower():
                            id_to_team[t_id] = "Palmeiras"
                            if espn_logo:
                                logos_dinamicos["Palmeiras"] = espn_logo
                            if score_raw.isdigit():
                                home_score = int(score_raw)
                        elif "toluca" in t_name.lower():
