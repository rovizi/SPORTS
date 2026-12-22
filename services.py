# -*- coding: utf-8 -*-

"""
services.py - API Esportes
Integrado com os 19 clubes e escudos da Pré-Libertadores 2027
e confrontos confirmados na aba Libertadores.
"""

from datetime import datetime, timedelta
import time
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo
import requests

try:
    from config import SPORTS_ENDPOINTS  # type: ignore
except Exception:
    SPORTS_ENDPOINTS: Dict[str, str] = {}

TZ_SAO_PAULO = ZoneInfo("America/Sao_Paulo")
ANTECEDENCIA_AO_VIVO = timedelta(minutes=10)

ESPN_MUNDIAL_URLS = [
    "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.cwc/scoreboard",
    "https://site.api.espn.com/apis/site/v2/sports/soccer/all/scoreboard",
]

CACHE_TTL_SEGUNDOS = 8
_CACHE_MUNDIAL: Dict[str, Any] = {"timestamp": 0.0, "data": None}

DATA_CONSULTA_ESPN = "20261216"
INICIO_PROXIMO_JOGO = "2026-12-16T13:00:00-03:00"

INICIO_MAMELODI_ENCERRADO = "2026-12-12T14:00:00-03:00"
PLACAR_FINAL_MAMELODI_HOME = 0
PLACAR_FINAL_MAMELODI_AWAY = 0

INICIO_TOLUCA_ENCERRADO = "2026-12-09T14:00:00-03:00"
PLACAR_FINAL_TOLUCA_HOME = 2
PLACAR_FINAL_TOLUCA_AWAY = 1

MINUTOS_1T = 45
ACRESCIMOS_1T = 2
DURACAO_INTERVALO_MIN = 15
MINUTOS_2T = 45
ACRESCIMOS_2T = 5
DURACAO_PRORROGACAO_MIN = 30  # 15' + 15'

PLACAR_FALLBACK_HOME = 0
PLACAR_FALLBACK_AWAY = 0

INTERVALO_MANUAL: Optional[bool] = None
PRORROGACAO_MANUAL: Optional[bool] = None
PENALTIS_MANUAL: Optional[bool] = None
ENCERRADO_MANUAL: bool = False

HOME_TEAM_PADRAO = "PSG"
AWAY_TEAM_PADRAO = "Mamelodi Sundowns"
VENUE_PADRAO = "Estádio Ahmad Bin Ali"
CIDADE_PADRAO = "Al Rayyan, Catar"
LOCAL_PARTIDA_PADRAO = f"{VENUE_PADRAO} ({CIDADE_PADRAO})"

ESCUDO_TOLUCA_OFICIAL = "https://i.postimg.cc/0NbP5Jrd/images-(1).png"

# Definido antes de COMPETICOES_2027_ENGATILHADAS para evitar NameError
ESCUDOS_PRE_LIBERTADORES_2027: Dict[str, str] = {
    "Santos": "https://i.postimg.cc/Ghnn4wZq/santos-fc.png",
    "Athletico-PR": "https://i.postimg.cc/CMHms3Rb/athletico-paranaense-logo-png-seeklogo-361913.png",
    "Montevideo City Torque": "https://i.postimg.cc/SNP86dfz/3.png",
    "América de Cali": "https://i.postimg.cc/Ls3nb3LC/32b80dede4853f5173e095aa1e3e65e8.png",
    "Aucas": "https://i.postimg.cc/SxTy21L9/6017.png",
    "Recoleta": "https://i.postimg.cc/CLMTGHxh/22517.png",
    "Deportivo La Guaira": "https://i.postimg.cc/fbcBqpHz/ab91b23ef07b3cbc3d7cd77e75fc7367.jpg",
    "Atlético Nacional": "https://i.postimg.cc/kGBNCpyy/Atletico-Nacional.png",
    "Libertad": "https://i.postimg.cc/1tTnG5py/Club-Libertad.png",
    "Nacional-URU": "https://i.postimg.cc/d3ynM0vR/Club-Nacional-de-Football-logo-(2012-2018).png",
    "Coquimbo Unido": "https://i.postimg.cc/xjzP1cDC/Coquimbo-Unido.png",
    "Deportivo Táchira": "https://i.postimg.cc/N02Kk2x5/deportivo-tachira-fc-logo-png-seeklogo-241640.png",
    "Independiente Rivadavia": "https://i.postimg.cc/zv2NQ0zb/escudo-oficial.png",
    "Universidad Católica-EQU": "https://i.postimg.cc/s2rkwtYH/Escudo-universidad-catolica-chile.png",
    "Everton": "https://i.postimg.cc/9X7vHmLD/Everton-FC-logo-2014.png",
    "Melgar": "https://i.postimg.cc/NFycXRt2/images.png",
    "The Strongest": "https://i.postimg.cc/L8DzqP80/i.png",
    "Real Potosí": "https://i.postimg.cc/zXRWkMXg/i-(1).png",
    "Sport Huancayo": "https://i.postimg.cc/hG41MrYg/i-(2).png",
}

ESCUDOS_CLUBES: Dict[str, str] = {
    "PSG": "https://i.postimg.cc/TPDSYYZR/67f8efbcea0016842bd6a259cc678a9c.png",
    "Palmeiras": "https://i.postimg.cc/DyV5yVpG/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "Mamelodi Sundowns": "https://i.postimg.cc/tJjHHVTL/b6248c14-6029-41e6-ad95-d6ed0d8f9186.png",
    "Toluca": ESCUDO_TOLUCA_OFICIAL,
    **ESCUDOS_PRE_LIBERTADORES_2027,
}

ESCUDOS_FALLBACK: Dict[str, str] = {
    "PSG": "https://i.postimg.cc/TPDSYYZR/67f8efbcea0016842bd6a259cc678a9c.png",
    "Palmeiras": "https://i.postimg.cc/DyV5yVpG/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "Mamelodi Sundowns": "https://i.postimg.cc/tJjHHVTL/b6248c14-6029-41e6-ad95-d6ed0d8f9186.png",
    "Toluca": ESCUDO_TOLUCA_OFICIAL,
    **ESCUDOS_PRE_LIBERTADORES_2027,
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

PRE_LIBERTADORES_2027_JOGOS: List[Dict[str, Any]] = [
    {
        "id": "pre-lib-2027-2f-everton-santos-ida",
        "fase": "2a_fase",
        "home_team": "Everton",
        "away_team": "Santos",
        "inicio_iso": "2027-02-16T21:30:00-03:00",
        "local": "Estádio Sausalito, Viña del Mar",
    },
    {
        "id": "pre-lib-2027-2f-santos-everton-volta",
        "fase": "2a_fase",
        "home_team": "Santos",
        "away_team": "Everton",
        "inicio_iso": "2027-02-23T21:30:00-03:00",
        "local": "Vila Belmiro, Santos",
    },
    {
        "id": "pre-lib-2027-2f-rivadavia-strongest-ida",
        "fase": "2a_fase",
        "home_team": "Independiente Rivadavia",
        "away_team": "The Strongest",
        "inicio_iso": "2027-02-16T21:30:00-03:00",
        "local": "Estádio Bautista Gargantini, Mendoza",
    },
    {
        "id": "pre-lib-2027-2f-strongest-rivadavia-volta",
        "fase": "2a_fase",
        "home_team": "The Strongest",
        "away_team": "Independiente Rivadavia",
        "inicio_iso": "2027-02-23T21:30:00-03:00",
        "local": "Estádio Hernando Siles, La Paz",
    },
    {
        "id": "pre-lib-2027-2f-coquimbo-america-cali-ida",
        "fase": "2a_fase",
        "home_team": "Coquimbo Unido",
        "away_team": "América de Cali",
        "inicio_iso": "2027-02-17T21:30:00-03:00",
        "local": "Coquimbo",
    },
    {
        "id": "pre-lib-2027-2f-america-cali-coquimbo-volta",
        "fase": "2a_fase",
        "home_team": "América de Cali",
        "away_team": "Coquimbo Unido",
        "inicio_iso": "2027-02-24T21:30:00-03:00",
        "local": "Cali",
    },
]

COMPETICOES_2027_ENGATILHADAS: Dict[str, Dict[str, Any]] = {
    "copa-do-brasil": {"nome": "Copa do Brasil", "temporada": 2027, "ativo": False, "jogos": []},
    "libertadores": {
        "nome": "Libertadores",
        "etapa": "Pré-Libertadores",
        "temporada": 2027,
        "ativo": True,
        "clubes_pre_libertadores": list(ESCUDOS_PRE_LIBERTADORES_2027.keys()),
        "jogos": PRE_LIBERTADORES_2027_JOGOS,
    },
    "copa-sul-americana": {"nome": "Copa Sul-Americana", "temporada": 2027, "ativo": False, "jogos": []},
}


def _para_sp(dt_str: str) -> datetime:
    dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        return dt.replace(tzinfo=TZ_SAO_PAULO)
    return dt.astimezone(TZ_SAO_PAULO)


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
        "pre-libertadores": "libertadores",
        "pré-libertadores": "libertadores",
        "pre libertadores": "libertadores",
        "pré libertadores": "libertadores",
        "copa libertadores": "libertadores",
    }
    return aliases.get(chave, chave)


def _resolver_escudo(
    time_nome: str,
    logo_espn: Optional[str] = None,
    logos_dinamicos: Optional[Dict[str, str]] = None,
) -> str:
    chave = (time_nome or "").strip()
    if not chave:
        return logo_espn or ""
    if "toluca" in chave.lower():
        return ESCUDO_TOLUCA_OFICIAL
    if logos_dinamicos and chave in logos_dinamicos and logos_dinamicos[chave]:
        return logos_dinamicos[chave]
    if chave in ESCUDOS_CLUBES and ESCUDOS_CLUBES[chave]:
        return ESCUDOS_CLUBES[chave]

    normalizado = chave.lower()
    for nome_oficial, url in ESCUDOS_CLUBES.items():
        if nome_oficial.lower() == normalizado and url:
            return url

    if "psg" in normalizado or "paris" in normalizado:
        return (logos_dinamicos or {}).get("PSG") or ESCUDOS_CLUBES["PSG"]
    if "palmeiras" in normalizado:
        return (logos_dinamicos or {}).get("Palmeiras") or ESCUDOS_CLUBES["Palmeiras"]
    if "mamelodi" in normalizado or "sundowns" in normalizado:
        return (logos_dinamicos or {}).get("Mamelodi Sundowns") or ESCUDOS_CLUBES["Mamelodi Sundowns"]
    if "melgar" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Melgar"]
    if "strongest" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["The Strongest"]
    if "potosi" in normalizado or "potosí" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Real Potosí"]
    if "huancayo" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Sport Huancayo"]
    if "nacional" in normalizado and ("uru" in normalizado or "uruguai" in normalizado or "uruguay" in normalizado):
        return ESCUDOS_PRE_LIBERTADORES_2027["Nacional-URU"]
    if "universidad catolica" in normalizado or "universidad católica" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Universidad Católica-EQU"]
    if "athletico" in normalizado or "paranaense" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Athletico-PR"]
    if "montevideo city" in normalizado or "torque" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Montevideo City Torque"]
    if "america de cali" in normalizado or "américa de cali" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["América de Cali"]
    if "la guaira" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Deportivo La Guaira"]
    if "atletico nacional" in normalizado or "atlético nacional" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Atlético Nacional"]
    if "coquimbo" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Coquimbo Unido"]
    if "tachira" in normalizado or "táchira" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Deportivo Táchira"]
    if "rivadavia" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Independiente Rivadavia"]
    if "recoleta" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Recoleta"]
    if "libertad" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Libertad"]
    if "everton" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Everton"]
    if "aucas" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Aucas"]
    if "santos" in normalizado:
        return ESCUDOS_PRE_LIBERTADORES_2027["Santos"]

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

        lado = "home" if time_gol.lower() == home_team.lower() else "away"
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


def _consultar_fonte_ao_vivo_proximo_jogo() -> Optional[Dict[str, Any]]:
    for url in ESPN_MUNDIAL_URLS:
        try:
            resp = requests.get(url, params={"dates": DATA_CONSULTA_ESPN}, timeout=6)
            if resp.status_code != 200:
                continue
            payload = resp.json()
            if not isinstance(payload, dict):
                continue
            for event in payload.get("events") or []:
                if not isinstance(event, dict):
                    continue
                nome_evento = (event.get("name") or "").lower()
                if ("psg" in nome_evento or "paris" in nome_evento) and (
                    "mamelodi" in nome_evento or "sundowns" in nome_evento
                ):
                    competitions = event.get("competitions") or [{}]
                    comp_data = competitions[0] if competitions and isinstance(competitions[0], dict) else {}
                    competitors = comp_data.get("competitors") or []

                    home_score = PLACAR_FALLBACK_HOME
                    away_score = PLACAR_FALLBACK_AWAY
                    home_score_90: Optional[int] = None
                    away_score_90: Optional[int] = None
                    pen_home: Optional[int] = None
                    pen_away: Optional[int] = None
                    cobrancas_penaltis: List[Dict[str, Any]] = []
                    id_to_team: Dict[str, str] = {}
                    logos_dinamicos: Dict[str, str] = {}

                    for c in competitors:
                        if not isinstance(c, dict):
                            continue
                        team_obj = c.get("team") or {}
                        t_name = team_obj.get("displayName") or ""
                        t_id = str(team_obj.get("id") or "")
                        score_raw = str(c.get("score") or "")

                        shootout_obj = c.get("shootoutScore")
                        pen_val: Optional[int] = None
                        if isinstance(shootout_obj, dict) and str(shootout_obj.get("value") or "").isdigit():
                            pen_val = int(shootout_obj["value"])
                        elif shootout_obj is not None and str(shootout_obj).isdigit():
                            pen_val = int(str(shootout_obj))

                        linescores = c.get("linescores") or []
                        soma_90 = 0
                        tem_linescore = False
                        for idx_ls, ls in enumerate(linescores):
                            if isinstance(ls, dict):
                                val_ls = ls.get("value")
                                if val_ls is not None and str(val_ls).replace(".", "", 1).isdigit():
                                    tem_linescore = True
                                    if idx_ls < 2:
                                        soma_90 += int(float(val_ls))

                        if "psg" in t_name.lower() or "paris" in t_name.lower():
                            id_to_team[t_id] = HOME_TEAM_PADRAO
                            if score_raw.isdigit():
                                home_score = int(score_raw)
                            if tem_linescore:
                                home_score_90 = soma_90
                            if pen_val is not None:
                                pen_home = pen_val
                        elif "mamelodi" in t_name.lower() or "sundowns" in t_name.lower():
                            id_to_team[t_id] = AWAY_TEAM_PADRAO
                            if score_raw.isdigit():
                                away_score = int(score_raw)
                            if tem_linescore:
                                away_score_90 = soma_90
                            if pen_val is not None:
                                pen_away = pen_val

                    gols_extraidos: List[Dict[str, str]] = []
                    for detail in comp_data.get("details") or []:
                        if isinstance(detail, dict) and detail.get("scoringPlay"):
                            t_id = str((detail.get("team") or {}).get("id") or "")
                            time_gol = id_to_team.get(t_id, HOME_TEAM_PADRAO)
                            athletes = detail.get("athletesInvolved") or []
                            autor = (athletes[0].get("displayName") if athletes and isinstance(athletes[0], dict) else None) or "Gol"
                            minuto = ((detail.get("clock") or {}).get("displayValue")) or ""
                            gols_extraidos.append({
                                "time": time_gol,
                                "jogador": autor,
                                "minuto": minuto,
                                "tipo": "Normal",
                            })

                    status_obj = event.get("status") or {}
                    status_type = status_obj.get("type") or {}
                    return {
                        "fonte": "espn_live",
                        "home_score": home_score,
                        "away_score": away_score,
                        "home_score_90": home_score_90 if home_score_90 is not None else home_score,
                        "away_score_90": away_score_90 if away_score_90 is not None else away_score,
                        "pen_home": pen_home,
                        "pen_away": pen_away,
                        "cobrancas_penaltis": cobrancas_penaltis,
                        "logos_dinamicos": logos_dinamicos,
                        "gols": gols_extraidos,
                        "status_name": (status_type.get("name") or "").lower(),
                        "status_state": (status_type.get("state") or "").lower(),
                        "status_detail": (status_type.get("detail") or "").lower(),
                        "display_clock": status_obj.get("displayClock") or "",
                        "period": int(status_obj.get("period") or 1),
                    }
        except Exception:
            continue
    return None


def _montar_payload_placares(
    home_score_90: int,
    away_score_90: int,
    home_score_atual: int,
    away_score_atual: int,
    pen_home: Optional[int],
    pen_away: Optional[int],
    teve_prorrogacao: bool,
    teve_penaltis: bool,
    em_penaltis: bool,
    cobrancas_penaltis: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    placar_90 = f"{home_score_90} x {away_score_90}"
    placar_atual = f"{home_score_atual} x {away_score_atual}"
    placar_penaltis = (
        f"{pen_home if pen_home is not None else 0} x {pen_away if pen_away is not None else 0}"
        if (teve_penaltis or em_penaltis or pen_home is not None or pen_away is not None)
        else None
    )

    if em_penaltis and placar_penaltis:
        exibicao_centro = f"{placar_atual} (Pen: {placar_penaltis})"
    elif teve_penaltis and placar_penaltis:
        exibicao_centro = f"{placar_atual} ({placar_penaltis} pen.)"
    else:
        exibicao_centro = placar_atual

    return {
        "placar": placar_atual,
        "home_score": home_score_atual,
        "away_score": away_score_atual,
        "exibicao_centro": exibicao_centro,
        "placar_90": placar_90,
        "placar_90_min": placar_90,
        "home_score_90": home_score_90,
        "away_score_90": away_score_90,
        "teve_prorrogacao": teve_prorrogacao,
        "placar_prorrogacao": placar_atual if teve_prorrogacao else None,
        "prorrogacao_home_score": home_score_atual if teve_prorrogacao else None,
        "prorrogacao_away_score": away_score_atual if teve_prorrogacao else None,
        "teve_penaltis": bool(teve_penaltis or em_penaltis),
        "placar_penaltis": placar_penaltis,
        "penaltis_home_score": pen_home if placar_penaltis is not None else None,
        "penaltis_away_score": pen_away if placar_penaltis is not None else None,
        "cobrancas_penaltis": cobrancas_penaltis or [],
    }


def _estado_encerrado_gelo(payload_placares: Dict[str, Any]) -> Dict[str, Any]:
    msg_final = "Partida finalizada"
    if payload_placares.get("placar_penaltis"):
        msg_final = f"Encerrado nos pênaltis ({payload_placares['placar_penaltis']}) • 90': {payload_placares['placar_90']}"
    elif payload_placares.get("teve_prorrogacao"):
        msg_final = f"Encerrado após prorrogação • 90': {payload_placares['placar_90']}"

    return {
        "aba": "encerrados",
        "status": "Encerrado",
        "estado_partida": "Partida finalizada",
        "periodo": "encerrado",
        "tempo_jogo": "FT",
        "cronometro": "90'" if not payload_placares.get("teve_prorrogacao") else "120'",
        "acrescimos": 0,
        "mensagem_topo": msg_final,
        "descricao_status": f"Encerrado • {msg_final}",
        "ao_vivo": False,
        "encerrado": True,
        **CORES_STATUS["gelo"],
    }


def _resolver_estado_partida(
    inicio_iso: str,
    home_score_90: int,
    away_score_90: int,
    home_score_atual: int,
    away_score_atual: int,
    dados_live: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    pen_home = dados_live.get("pen_home") if dados_live else None
    pen_away = dados_live.get("pen_away") if dados_live else None
    cobrancas = dados_live.get("cobrancas_penaltis") if dados_live else []

    s_name = (dados_live or {}).get("status_name", "")
    s_state = (dados_live or {}).get("status_state", "")
    s_detail = (dados_live or {}).get("status_detail", "")
    clock = (dados_live or {}).get("display_clock", "")
    period_num = int((dados_live or {}).get("period") or 1)

    agora = datetime.now(TZ_SAO_PAULO)
    inicio = _para_sp(inicio_iso)
    janela_abertura = inicio - ANTECEDENCIA_AO_VIVO
    fim_1t = inicio + timedelta(minutes=MINUTOS_1T + ACRESCIMOS_1T)
    fim_intervalo = fim_1t + timedelta(minutes=DURACAO_INTERVALO_MIN)
    fim_90 = fim_intervalo + timedelta(minutes=MINUTOS_2T + ACRESCIMOS_2T)
    fim_prorrogacao = fim_90 + timedelta(minutes=DURACAO_PRORROGACAO_MIN)

    empatado_90 = home_score_90 == away_score_90
    empatado_atual = home_score_atual == away_score_atual

    foi_para_penaltis = (
        PENALTIS_MANUAL is True
        or "shootout" in s_name
        or "penalty" in s_name
        or "penalt" in s_detail
        or "shootout" in s_detail
        or pen_home is not None
        or pen_away is not None
    )

    em_penaltis = (
        PENALTIS_MANUAL is True
        or (("shootout" in s_name or "penalty" in s_name or "penalt" in s_detail or "shootout" in s_detail) and s_state != "post")
    )

    foi_para_prorrogacao = (
        PRORROGACAO_MANUAL is True
        or foi_para_penaltis
        or period_num >= 3
        or "extra" in s_name
        or "aet" in s_name
        or "prorroga" in s_detail
        or "extra" in s_detail
        or (not ENCERRADO_MANUAL and empatado_90 and agora > fim_90 and s_state != "post")
    )

    payload_placares = _montar_payload_placares(
        home_score_90=home_score_90,
        away_score_90=away_score_90,
        home_score_atual=home_score_atual,
        away_score_atual=away_score_atual,
        pen_home=pen_home,
        pen_away=pen_away,
        teve_prorrogacao=foi_para_prorrogacao,
        teve_penaltis=foi_para_penaltis,
        em_penaltis=em_penaltis,
        cobrancas_penaltis=cobrancas,
    )

    fonte_finalizou = s_name in ["status_final", "final", "completed"] or s_state == "post"
    if ENCERRADO_MANUAL or (fonte_finalizou and not em_penaltis):
        return {**payload_placares, **_estado_encerrado_gelo(payload_placares)}

    if em_penaltis:
        placar_pen = payload_placares["placar_penaltis"] or "0 x 0"
        return {
            **payload_placares,
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "Pênaltis",
            "periodo": "penaltis",
            "tempo_jogo": "Pênaltis",
            "cronometro": f"PEN {placar_pen}",
            "acrescimos": 0,
            "mensagem_topo": f"Pênaltis • {placar_pen}",
            "descricao_status": f"Em andamento • Pênaltis ({placar_pen})",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    if foi_para_prorrogacao:
        relogio_et = clock or "90:00"
        etapa_et = "2º Tempo da Prorrogação" if period_num >= 4 else "1º Tempo da Prorrogação"
        return {
            **payload_placares,
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": etapa_et,
            "periodo": "prorrogacao",
            "tempo_jogo": "Prorrogação",
            "cronometro": relogio_et,
            "acrescimos": 0,
            "mensagem_topo": f"Prorrogação • {relogio_et}",
            "descricao_status": f"Em andamento • {etapa_et} ({relogio_et})",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    if dados_live and (s_state == "in" or s_name in ["status_in_progress", "live", "in-progress"]):
        if "halftime" in s_name or "intermission" in s_name or "interval" in s_name or INTERVALO_MANUAL is True:
            return {
                **payload_placares,
                "aba": "ao_vivo",
                "status": "Intervalo",
                "estado_partida": "Intervalo",
                "periodo": "intervalo",
                "tempo_jogo": "Intervalo",
                "cronometro": "INT",
                "acrescimos": 0,
                "mensagem_topo": "Intervalo",
                "descricao_status": "Ao vivo • Intervalo",
                "ao_vivo": True,
                "encerrado": False,
                **CORES_STATUS["amarelo"],
            }
        etapa = "2º Tempo" if period_num >= 2 else "1º Tempo"
        periodo_slug = "2_tempo" if period_num >= 2 else "1_tempo"
        relogio = clock or ("45:00" if period_num >= 2 else "00:00")
        return {
            **payload_placares,
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": etapa,
            "periodo": periodo_slug,
            "tempo_jogo": etapa,
            "cronometro": relogio,
            "acrescimos": 0,
            "mensagem_topo": f"{etapa} • {relogio}",
            "descricao_status": f"Em andamento • {etapa} ({relogio})",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    if agora < janela_abertura:
        return {
            **payload_placares,
            "exibicao_centro": "vs",
            "placar": None,
            "aba": "agendados",
            "status": "Agendado",
            "estado_partida": "Agendado",
            "periodo": "agendado",
            "tempo_jogo": None,
            "cronometro": None,
            "acrescimos": 0,
            "mensagem_topo": None,
            "descricao_status": "Agendado",
            "ao_vivo": False,
            "encerrado": False,
            **CORES_STATUS["neutro"],
        }

    if INTERVALO_MANUAL is True or (INTERVALO_MANUAL is None and fim_1t <= agora < fim_intervalo):
        return {
            **payload_placares,
            "aba": "ao_vivo",
            "status": "Intervalo",
            "estado_partida": "Intervalo",
            "periodo": "intervalo",
            "tempo_jogo": "Intervalo",
            "cronometro": "INT",
            "acrescimos": 0,
            "mensagem_topo": "Intervalo",
            "descricao_status": "Ao vivo • Intervalo",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["amarelo"],
        }

    if agora < fim_1t and INTERVALO_MANUAL is not False:
        total_segs = max(0, int((agora - inicio).total_seconds()))
        mins_passados = total_segs // 60
        segs_no_min = total_segs % 60
        acrescimo_atual = max(0, mins_passados - MINUTOS_1T)
        cronometro = _formatar_relogio_tempo(0, MINUTOS_1T, mins_passados, segs_no_min)
        return {
            **payload_placares,
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "1º Tempo",
            "periodo": "1_tempo",
            "tempo_jogo": "1º Tempo",
            "cronometro": cronometro,
            "acrescimos": acrescimo_atual,
            "mensagem_topo": f"1º Tempo • {cronometro}",
            "descricao_status": f"Em andamento • 1º Tempo ({cronometro})",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    if agora <= fim_90:
        decorrido_2t = max(timedelta(0), agora - fim_intervalo)
        total_segs_2t = int(decorrido_2t.total_seconds())
        mins_2t = total_segs_2t // 60
        segs_2t = total_segs_2t % 60
        acrescimo_2t = max(0, (MINUTOS_2T + mins_2t) - 90)
        cronometro_2t = _formatar_relogio_tempo(MINUTOS_2T, 90, mins_2t, segs_2t)
        return {
            **payload_placares,
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "2º Tempo",
            "periodo": "2_tempo",
            "tempo_jogo": "2º Tempo",
            "cronometro": cronometro_2t,
            "acrescimos": acrescimo_2t,
            "mensagem_topo": f"2º Tempo • {cronometro_2t}",
            "descricao_status": f"Em andamento • 2º Tempo ({cronometro_2t})",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    if empatado_90 and agora <= fim_prorrogacao:
        decorrido_et = max(timedelta(0), agora - fim_90)
        total_segs_et = int(decorrido_et.total_seconds())
        mins_et = total_segs_et // 60
        segs_et = total_segs_et % 60
        cronometro_et = _formatar_relogio_tempo(90, 120, mins_et, segs_et)
        return {
            **payload_placares,
            "teve_prorrogacao": True,
            "placar_prorrogacao": payload_placares["placar"],
            "prorrogacao_home_score": home_score_atual,
            "prorrogacao_away_score": away_score_atual,
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "Prorrogação",
            "periodo": "prorrogacao",
            "tempo_jogo": "Prorrogação",
            "cronometro": cronometro_et,
            "acrescimos": 0,
            "mensagem_topo": f"Prorrogação • {cronometro_et}",
            "descricao_status": f"Em andamento • Prorrogação ({cronometro_et})",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    if empatado_90 and empatado_atual and agora > fim_prorrogacao:
        placar_pen = payload_placares["placar_penaltis"] or "0 x 0"
        return {
            **payload_placares,
            "teve_prorrogacao": True,
            "teve_penaltis": True,
            "placar_penaltis": placar_pen,
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "Pênaltis",
            "periodo": "penaltis",
            "tempo_jogo": "Pênaltis",
            "cronometro": f"PEN {placar_pen}",
            "acrescimos": 0,
            "mensagem_topo": f"Pênaltis • {placar_pen}",
            "descricao_status": f"Em andamento • Pênaltis ({placar_pen})",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    return {**payload_placares, **_estado_encerrado_gelo(payload_placares)}


def _montar_proximo_jogo(agora: datetime, dados_live: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    home_team = HOME_TEAM_PADRAO
    away_team = AWAY_TEAM_PADRAO
    local_partida = LOCAL_PARTIDA_PADRAO
    inicio_dt = _para_sp(INICIO_PROXIMO_JOGO)

    logos_dinamicos = (dados_live or {}).get("logos_dinamicos") or {}
    escudo_home = _resolver_escudo(home_team, logos_dinamicos=logos_dinamicos)
    escudo_away = _resolver_escudo(away_team, logos_dinamicos=logos_dinamicos)

    home_score_90 = int((dados_live or {}).get("home_score_90", PLACAR_FALLBACK_HOME))
    away_score_90 = int((dados_live or {}).get("away_score_90", PLACAR_FALLBACK_AWAY))
    home_score_atual = int((dados_live or {}).get("home_score", PLACAR_FALLBACK_HOME))
    away_score_atual = int((dados_live or {}).get("away_score", PLACAR_FALLBACK_AWAY))

    estado = _resolver_estado_partida(
        inicio_iso=INICIO_PROXIMO_JOGO,
        home_score_90=home_score_90,
        away_score_90=away_score_90,
        home_score_atual=home_score_atual,
        away_score_atual=away_score_atual,
        dados_live=dados_live,
    )
    dados_gols = _processar_gols(
        gols_brutos=(dados_live or {}).get("gols") or [],
        home_team=home_team,
        away_team=away_team,
        home_score=estado["home_score"],
        away_score=estado["away_score"],
        logos_dinamicos=logos_dinamicos,
    )
    info_dia = _resolver_dia_relativo(inicio_dt, agora)

    return {
        "id": "mundial-psg-mamelodi-sundowns-2026-12-16",
        "campeonato": "Mundial de Clubes",
        "competicao_slug": "mundial-de-clubes",
        "fonte_dados": (dados_live or {}).get("fonte") or "agendado_padrao",
        "atualizado_em": agora.isoformat(),
        "intervalo_polling_segundos": 10,
        "name": f"{home_team} vs {away_team}",
        "match_label": f"{home_team} vs {away_team}",
        "home_team": home_team,
        "away_team": away_team,
        "home_logo": escudo_home,
        "away_logo": escudo_away,
        "escudo_mandante": escudo_home,
        "escudo_visitante": escudo_away,
        "local": local_partida,
        "venue": VENUE_PADRAO,
        "city": CIDADE_PADRAO,
        "data": inicio_dt.strftime("%d/%m/%Y"),
        "horario": inicio_dt.strftime("%H:%M"),
        "dia_relativo": info_dia["dia_relativo"],
        "rotulo_dia": info_dia["rotulo_dia"],
        "texto_chamada": info_dia["texto_chamada"],
        "data_horario_formatado": f"{inicio_dt.strftime('%d/%m/%Y')} às {inicio_dt.strftime('%H:%M')}",
        "date": inicio_dt.isoformat(),
        "aba": estado["aba"],
        "status": estado["status"],
        "estado_partida": estado["estado_partida"],
        "periodo": estado["periodo"],
        "tempo_jogo": estado["tempo_jogo"],
        "cronometro": estado["cronometro"],
        "acrescimos": estado["acrescimos"],
        "mensagem_topo": estado["mensagem_topo"],
        "descricao_status": estado["descricao_status"],
        "cor_status": estado["cor_status"],
        "cor": estado["cor"],
        "badge_color": estado["badge_color"],
        "cor_hex": estado["cor_hex"],
        "ao_vivo": estado["ao_vivo"],
        "encerrado": estado["encerrado"],
        "teve_prorrogacao": estado["teve_prorrogacao"],
        "teve_penaltis": estado["teve_penaltis"],
        "exibicao_centro": estado["exibicao_centro"],
        **dados_gols,
    }


def _montar_jogo_encerrado_fixo(
    jogo_id: str,
    home_team: str,
    away_team: str,
    inicio_iso: str,
    home_score: int,
    away_score: int,
    agora: datetime,
    local: str = "",
) -> Dict[str, Any]:
    inicio_dt = _para_sp(inicio_iso)
    escudo_home = _resolver_escudo(home_team)
    escudo_away = _resolver_escudo(away_team)
    payload_placares = _montar_payload_placares(
        home_score_90=home_score,
        away_score_90=away_score,
        home_score_atual=home_score,
        away_score_atual=away_score,
        pen_home=None,
        pen_away=None,
        teve_prorrogacao=False,
        teve_penaltis=False,
        em_penaltis=False,
    )
    estado = _estado_encerrado_gelo(payload_placares)
    dados_gols = _processar_gols([], home_team, away_team, home_score, away_score)
    info_dia = _resolver_dia_relativo(inicio_dt, agora)

    return {
        "id": jogo_id,
        "campeonato": "Mundial de Clubes",
        "competicao_slug": "mundial-de-clubes",
        "fonte_dados": "historico_encerrado",
        "atualizado_em": agora.isoformat(),
        "intervalo_polling_segundos": 10,
        "name": f"{home_team} vs {away_team}",
        "match_label": f"{home_team} vs {away_team}",
        "home_team": home_team,
        "away_team": away_team,
        "home_logo": escudo_home,
        "away_logo": escudo_away,
        "escudo_mandante": escudo_home,
        "escudo_visitante": escudo_away,
        "local": local,
        "data": inicio_dt.strftime("%d/%m/%Y"),
        "horario": inicio_dt.strftime("%H:%M"),
        "dia_relativo": info_dia["dia_relativo"],
        "rotulo_dia": info_dia["rotulo_dia"],
        "texto_chamada": info_dia["texto_chamada"],
        "data_horario_formatado": f"{inicio_dt.strftime('%d/%m/%Y')} às {inicio_dt.strftime('%H:%M')}",
        "date": inicio_dt.isoformat(),
        **estado,
        **dados_gols,
    }


def listar_pre_libertadores_2027(agora: Optional[datetime] = None) -> List[Dict[str, Any]]:
    ref = agora or datetime.now(TZ_SAO_PAULO)
    jogos_formatados: List[Dict[str, Any]] = []

    for indice, jogo in enumerate(PRE_LIBERTADORES_2027_JOGOS, start=1):
        home_team = (jogo.get("home_team") or "").strip()
        away_team = (jogo.get("away_team") or "").strip()
        inicio_iso = jogo.get("inicio_iso") or ""
        if not home_team or not away_team or not inicio_iso:
            continue

        inicio_dt = _para_sp(inicio_iso)
        info_dia = _resolver_dia_relativo(inicio_dt, ref)
        home_score = int(jogo.get("home_score", PLACAR_FALLBACK_HOME))
        away_score = int(jogo.get("away_score", PLACAR_FALLBACK_AWAY))
        estado = _resolver_estado_partida(
            inicio_iso=inicio_iso,
            home_score_90=int(jogo.get("home_score_90", home_score)),
            away_score_90=int(jogo.get("away_score_90", away_score)),
            home_score_atual=home_score,
            away_score_atual=away_score,
            dados_live=jogo.get("dados_live"),
        )
        dados_gols = _processar_gols(
            gols_brutos=jogo.get("gols") or [],
            home_team=home_team,
            away_team=away_team,
            home_score=estado["home_score"],
            away_score=estado["away_score"],
        )

        escudo_home = _resolver_escudo(home_team)
        escudo_away = _resolver_escudo(away_team)
        jogos_formatados.append({
            "id": jogo.get("id") or f"pre-libertadores-2027-{indice}",
            "campeonato": "Pré-Libertadores",
            "competicao_slug": "libertadores",
            "temporada": 2027,
            "fase": jogo.get("fase"),
            "fonte_dados": jogo.get("fonte_dados") or "tabela_oficial",
            "atualizado_em": ref.isoformat(),
            "intervalo_polling_segundos": 10,
            "name": f"{home_team} vs {away_team}",
            "match_label": f"{home_team} vs {away_team}",
            "home_team": home_team,
            "away_team": away_team,
            "home_logo": escudo_home,
            "away_logo": escudo_away,
            "escudo_mandante": escudo_home,
            "escudo_visitante": escudo_away,
            "local": jogo.get("local") or "",
            "data": inicio_dt.strftime("%d/%m/%Y"),
            "horario": inicio_dt.strftime("%H:%M"),
            "dia_relativo": info_dia["dia_relativo"],
            "rotulo_dia": info_dia["rotulo_dia"],
            "texto_chamada": info_dia["texto_chamada"],
            "data_horario_formatado": f"{inicio_dt.strftime('%d/%m/%Y')} às {inicio_dt.strftime('%H:%M')}",
            "date": inicio_dt.isoformat(),
            **estado,
            **dados_gols,
        })

    return jogos_formatados


def obter_payload_mundial(forcar_atualizacao: bool = False) -> Dict[str, Any]:
    agora_ts = time.monotonic()
    if (
        not forcar_atualizacao
        and _CACHE_MUNDIAL["data"] is not None
        and (agora_ts - float(_CACHE_MUNDIAL["timestamp"])) < CACHE_TTL_SEGUNDOS
    ):
        return _CACHE_MUNDIAL["data"]

    agora = datetime.now(TZ_SAO_PAULO)
    dados_live = _consultar_fonte_ao_vivo_proximo_jogo()
    proximo = _montar_proximo_jogo(agora, dados_live=dados_live)
    mamelodi_encerrado = _montar_jogo_encerrado_fixo(
        jogo_id="mundial-palmeiras-mamelodi-sundowns-2026-12-12",
        home_team="Palmeiras",
        away_team="Mamelodi Sundowns",
        inicio_iso=INICIO_MAMELODI_ENCERRADO,
        home_score=PLACAR_FINAL_MAMELODI_HOME,
        away_score=PLACAR_FINAL_MAMELODI_AWAY,
        agora=agora,
    )
    toluca_encerrado = _montar_jogo_encerrado_fixo(
        jogo_id="mundial-palmeiras-toluca-2026-12-09",
        home_team="Palmeiras",
        away_team="Toluca",
        inicio_iso=INICIO_TOLUCA_ENCERRADO,
        home_score=PLACAR_FINAL_TOLUCA_HOME,
        away_score=PLACAR_FINAL_TOLUCA_AWAY,
        agora=agora,
    )

    jogos = [proximo, mamelodi_encerrado, toluca_encerrado]
    payload: Dict[str, Any] = {
        "campeonato": "Mundial de Clubes",
        "competicao_slug": "mundial-de-clubes",
        "atualizado_em": agora.isoformat(),
        "intervalo_polling_segundos": 10,
        "jogos": jogos,
        "ao_vivo": [j for j in jogos if j.get("aba") == "ao_vivo"],
        "agendados": [j for j in jogos if j.get("aba") == "agendados"],
        "encerrados": [j for j in jogos if j.get("aba") == "encerrados"],
        "competicoes_2027": COMPETICOES_2027_ENGATILHADAS,
    }
    _CACHE_MUNDIAL["timestamp"] = agora_ts
    _CACHE_MUNDIAL["data"] = payload
    return payload


def listar_jogos(sport: Optional[str] = None, aba: Optional[str] = None) -> Dict[str, Any]:
    slug = _normalizar_slug_competicao(sport or "mundial-de-clubes")
    if slug == "libertadores":
        agora = datetime.now(TZ_SAO_PAULO)
        jogos_pre_lib = listar_pre_libertadores_2027(agora=agora)
        filtro_aba = (aba or "").strip().lower()
        if filtro_aba:
            jogos_pre_lib = [j for j in jogos_pre_lib if (j.get("aba") or "").lower() == filtro_aba]
        return {
            "campeonato": "Pré-Libertadores",
            "competicao_slug": "libertadores",
            "temporada": 2027,
            "atualizado_em": agora.isoformat(),
            "intervalo_polling_segundos": 10,
            "clubes": ESCUDOS_PRE_LIBERTADORES_2027,
            "jogos": jogos_pre_lib,
        }

    payload = obter_payload_mundial()
    jogos = list(payload.get("jogos") or [])
    filtro_aba = (aba or "").strip().lower()
    if filtro_aba in {"ao_vivo", "agendados", "encerrados"}:
        jogos = [j for j in jogos if (j.get("aba") or "").lower() == filtro_aba]
    return {
        **payload,
        "jogos": jogos,
    }


def obter_jogo(jogo_id: str, sport: Optional[str] = None) -> Optional[Dict[str, Any]]:
    alvo = (jogo_id or "").strip()
    if not alvo:
        return None
    for jogo in listar_pre_libertadores_2027():
        if str(jogo.get("id") or "") == alvo:
            return jogo
    payload = obter_payload_mundial()
    for jogo in payload.get("jogos") or []:
        if str(jogo.get("id") or "") == alvo:
            return jogo
    return None


class SportsService:
    def __init__(self, endpoints: Optional[Dict[str, str]] = None) -> None:
        self.endpoints = endpoints if endpoints is not None else SPORTS_ENDPOINTS

    def listar_jogos(self, sport: Optional[str] = None, aba: Optional[str] = None) -> Dict[str, Any]:
        return listar_jogos(sport=sport, aba=aba)

    def obter_jogo(self, jogo_id: str, sport: Optional[str] = None) -> Optional[Dict[str, Any]]:
        return obter_jogo(jogo_id=jogo_id, sport=sport)

    def obter_mundial(self, forcar_atualizacao: bool = False) -> Dict[str, Any]:
        return obter_payload_mundial(forcar_atualizacao=forcar_atualizacao)

    def listar_pre_libertadores_2027(self, agora: Optional[datetime] = None) -> List[Dict[str, Any]]:
        return listar_pre_libertadores_2027(agora=agora)

    def obter_escudo(self, time_nome: str, logo_espn: Optional[str] = None) -> str:
        return _resolver_escudo(time_nome=time_nome, logo_espn=logo_espn)
