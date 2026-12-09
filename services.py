
# -*- coding: utf-8 -*-

"""
services.py - API Esportes
Retorna no Mundial de Clubes:
1. Palmeiras vs Mamelodi Sundowns (12/12/2026 às 14:00 BRT) na aba "agendados"
   (com escudos atualizados, polling de 10s, gols, 90', prorrogação, pênaltis e encerrados).
2. Palmeiras vs Toluca (09/12/2026 às 14:00 BRT) mantido na aba "encerrados"
   (cor gelo #e2e8f0) com o escudo do Toluca atualizado e o placar final da partida normal.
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

# Próxima partida: 12/12/2026 às 14:00 BRT
DATA_CONSULTA_ESPN = "20261212"
INICIO_PROXIMO_JOGO = "2026-12-12T14:00:00-03:00"

# Partida encerrada mantida no histórico: 09/12/2026 às 14:00 BRT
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

HOME_TEAM_PADRAO = "Palmeiras"
AWAY_TEAM_PADRAO = "Mamelodi Sundowns"
LOCAL_PARTIDA_PADRAO = "Estádio Jassim Bin Hamad (Doha, Catar)"
VENUE_PADRAO = "Estádio Jassim Bin Hamad"
CIDADE_PADRAO = "Doha, Catar"

ESCUDO_TOLUCA_OFICIAL = "https://i.postimg.cc/0NbP5Jrd/images-(1).png"

ESCUDOS_CLUBES: Dict[str, str] = {
    "Palmeiras": "https://i.postimg.cc/DyV5yVpG/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "Mamelodi Sundowns": "https://i.postimg.cc/4xkvZzdQ/b6248c14-6029-41e6-ad95-d6ed0d8f9186.png",
    "Toluca": ESCUDO_TOLUCA_OFICIAL,
}

ESCUDOS_FALLBACK: Dict[str, str] = {
    "Palmeiras": "https://i.postimg.cc/DyV5yVpG/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "Mamelodi Sundowns": "https://i.postimg.cc/4xkvZzdQ/b6248c14-6029-41e6-ad95-d6ed0d8f9186.png",
    "Toluca": ESCUDO_TOLUCA_OFICIAL,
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
        "copa libertadores": "libertadores",
    }
    return aliases.get(chave, chave)


def _resolver_escudo(
    time_nome: str,
    logo_espn: Optional[str] = None,
    logos_dinamicos: Optional[Dict[str, str]] = None,
) -> str:
    chave = (time_nome or "").strip()
    if "toluca" in chave.lower():
        return ESCUDO_TOLUCA_OFICIAL
    if logos_dinamicos and chave in logos_dinamicos and logos_dinamicos[chave]:
        return logos_dinamicos[chave]
    if chave in ESCUDOS_CLUBES and ESCUDOS_CLUBES[chave]:
        return ESCUDOS_CLUBES[chave]
    if "palmeiras" in chave.lower():
        return (logos_dinamicos or {}).get("Palmeiras") or ESCUDOS_CLUBES["Palmeiras"]
    if "mamelodi" in chave.lower() or "sundowns" in chave.lower():
        return (logos_dinamicos or {}).get("Mamelodi Sundowns") or ESCUDOS_CLUBES["Mamelodi Sundowns"]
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
                if "palmeiras" in nome_evento and ("mamelodi" in nome_evento or "sundowns" in nome_evento):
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

                        if "palmeiras" in t_name.lower():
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
    placar_prorrogacao = f"{home_score_atual} x {away_score_atual}" if teve_prorrogacao else None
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
        "placar_prorrogacao": placar_prorrogacao,
        "prorrogacao_home_score": home_score_atual if teve_prorrogacao else None,
        "pror
