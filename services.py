# -*- coding: utf-8 -*-

"""
services.py - API Esportes
Retorna no Mundial de Clubes:
1. PSG vs Mamelodi Sundowns (16/12/2026 às 13:00 BRT)
   (com escudos atualizados, polling de 10s, gols, 90', prorrogação, pênaltis e encerrados).
2. Palmeiras vs Mamelodi Sundowns (12/12/2026 às 14:00 BRT) mantido na aba "encerrados"
   (cor gelo #e2e8f0) com placar final 0 x 0.
3. Palmeiras vs Toluca (09/12/2026 às 14:00 BRT) mantido na aba "encerrados"
   (cor gelo #e2e8f0) com o escudo do Toluca atualizado e placar final 2 x 1.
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

# Próxima partida: 16/12/2026 às 13:00 BRT
DATA_CONSULTA_ESPN = "20261216"
INICIO_PROXIMO_JOGO = "2026-12-16T13:00:00-03:00"

# Partidas encerradas mantidas no histórico até janeiro:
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

ESCUDOS_CLUBES: Dict[str, str] = {
    "PSG": "https://i.postimg.cc/TPDSYYZR/67f8efbcea0016842bd6a259cc678a9c.png",
    "Palmeiras": "https://i.postimg.cc/DyV5yVpG/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "Mamelodi Sundowns": "https://i.postimg.cc/tJjHHVTL/b6248c14-6029-41e6-ad95-d6ed0d8f9186.png",
    "Toluca": ESCUDO_TOLUCA_OFICIAL,
}

ESCUDOS_FALLBACK: Dict[str, str] = {
    "PSG": "https://i.postimg.cc/TPDSYYZR/67f8efbcea0016842bd6a259cc678a9c.png",
    "Palmeiras": "https://i.postimg.cc/DyV5yVpG/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "Mamelodi Sundowns": "https://i.postimg.cc/tJjHHVTL/b6248c14-6029-41e6-ad95-d6ed0d8f9186.png",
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
    if "psg" in chave.lower() or "paris" in chave.lower():
        return (logos_dinamicos or {}).get("PSG") or ESCUDOS_CLUBES["PSG"]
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

        lado = (
            "home"
            if (
                "psg" in time_gol.lower()
                or "paris" in time_gol.lower()
                or "palmeiras" in time_gol.lower()
                or time_gol.lower() == home_team.lower()
            )
            else "away"
        )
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

    fonte_finalizou = (s_name in ["status_final", "final", "completed"] or s_state == "post")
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
        "placar": estado["placar"],
        "home_score": estado["home_score"],
        "away_score": estado["away_score"],
        "placar_90": estado["placar_90"],
        "placar_90_min": estado["placar_90_min"],
        "home_score_90": estado["home_score_90"],
        "away_score_90": estado["away_score_90"],
        "placar_prorrogacao": estado["placar_prorrogacao"],
        "prorrogacao_home_score": estado["prorrogacao_home_score"],
        "prorrogacao_away_score": estado["prorrogacao_away_score"],
        "placar_penaltis": estado["placar_penaltis"],
        "penaltis_home_score": estado["penaltis_home_score"],
        "penaltis_away_score": estado["penaltis_away_score"],
        "cobrancas_penaltis": estado["cobrancas_penaltis"],
        "total_gols": dados_gols["total_gols"],
        "gols": dados_gols["gols"],
        "goals": dados_gols["goals"],
        "gols_mandante": dados_gols["gols_mandante"],
        "gols_visitante": dados_gols["gols_visitante"],
        "resumo_gols": dados_gols["resumo_gols"],
        "details": f"Mundial de Clubes • {local_partida} • {info_dia['texto_chamada']}",
    }


def _montar_jogo_palmeiras_mamelodi_encerrado(agora: datetime) -> Dict[str, Any]:
    home_team = "Palmeiras"
    away_team = "Mamelodi Sundowns"
    local_partida = "Estádio Jassim Bin Hamad (Doha, Catar)"
    inicio_dt = _para_sp(INICIO_MAMELODI_ENCERRADO)

    escudo_home = _resolver_escudo(home_team)
    escudo_away = _resolver_escudo(away_team)
    dados_gols = _processar_gols(
        [],
        home_team,
        away_team,
        PLACAR_FINAL_MAMELODI_HOME,
        PLACAR_FINAL_MAMELODI_AWAY,
    )
    payload_placares = _montar_payload_placares(
        home_score_90=PLACAR_FINAL_MAMELODI_HOME,
        away_score_90=PLACAR_FINAL_MAMELODI_AWAY,
        home_score_atual=PLACAR_FINAL_MAMELODI_HOME,
        away_score_atual=PLACAR_FINAL_MAMELODI_AWAY,
        pen_home=None,
        pen_away=None,
        teve_prorrogacao=False,
        teve_penaltis=False,
        em_penaltis=False,
        cobrancas_penaltis=[],
    )
    estado = _estado_encerrado_gelo(payload_placares)
    info_dia = _resolver_dia_relativo(inicio_dt, agora)

    return {
        "id": "mundial-palmeiras-mamelodi-sundowns-2026-12-12",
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
        "local": local_partida,
        "venue": "Estádio Jassim Bin Hamad",
        "city": "Doha, Catar",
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
        "teve_prorrogacao": payload_placares["teve_prorrogacao"],
        "teve_penaltis": payload_placares["teve_penaltis"],
        "exibicao_centro": payload_placares["exibicao_centro"],
        "placar": payload_placares["placar"],
        "home_score": payload_placares["home_score"],
        "away_score": payload_placares["away_score"],
        "placar_90": payload_placares["placar_90"],
        "placar_90_min": payload_placares["placar_90_min"],
        "home_score_90": payload_placares["home_score_90"],
        "away_score_90": payload_placares["away_score_90"],
        "placar_prorrogacao": payload_placares["placar_prorrogacao"],
        "prorrogacao_home_score": payload_placares["prorrogacao_home_score"],
        "prorrogacao_away_score": payload_placares["prorrogacao_away_score"],
        "placar_penaltis": payload_placares["placar_penaltis"],
        "penaltis_home_score": payload_placares["penaltis_home_score"],
        "penaltis_away_score": payload_placares["penaltis_away_score"],
        "cobrancas_penaltis": payload_placares["cobrancas_penaltis"],
        "total_gols": dados_gols["total_gols"],
        "gols": dados_gols["gols"],
        "goals": dados_gols["goals"],
        "gols_mandante": dados_gols["gols_mandante"],
        "gols_visitante": dados_gols["gols_visitante"],
        "resumo_gols": dados_gols["resumo_gols"],
        "details": f"Mundial de Clubes • {local_partida} • {info_dia['texto_chamada']}",
    }


def _montar_jogo_toluca_encerrado(agora: datetime) -> Dict[str, Any]:
    home_team = "Palmeiras"
    away_team = "Toluca"
    local_partida = "Estádio Jassim Bin Hamad (Doha, Catar)"
    inicio_dt = _para_sp(INICIO_TOLUCA_ENCERRADO)

    escudo_home = _resolver_escudo(home_team)
    escudo_away = ESCUDO_TOLUCA_OFICIAL
    dados_gols = _processar_gols([], home_team, away_team, PLACAR_FINAL_TOLUCA_HOME, PLACAR_FINAL_TOLUCA_AWAY)
    payload_placares = _montar_payload_placares(
        home_score_90=PLACAR_FINAL_TOLUCA_HOME,
        away_score_90=PLACAR_FINAL_TOLUCA_AWAY,
        home_score_atual=PLACAR_FINAL_TOLUCA_HOME,
        away_score_atual=PLACAR_FINAL_TOLUCA_AWAY,
        pen_home=None,
        pen_away=None,
        teve_prorrogacao=False,
        teve_penaltis=False,
        em_penaltis=False,
        cobrancas_penaltis=[],
    )
    estado = _estado_encerrado_gelo(payload_placares)
    info_dia = _resolver_dia_relativo(inicio_dt, agora)

    return {
        "id": "mundial-palmeiras-toluca-2026-12-09",
        "campeonato": "Mundial de Clubes",
        "competicao_slug": "mundial-de-clubes",
        "fonte_dados": "historico_encerrado",
        "atualizado_em": agora.isoformat(),
        "intervalo_polling_segundos": 10,
        "name": f"{away_team} vs {home_team}",
        "match_label": f"{home_team} vs {away_team}",
        "home_team": home_team,
        "away_team": away_team,
        "home_logo": escudo_home,
        "away_logo": escudo_away,
        "escudo_mandante": escudo_home,
        "escudo_visitante": escudo_away,
        "local": local_partida,
        "venue": "Estádio Jassim Bin Hamad",
        "city": "Doha, Catar",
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
        "teve_prorrogacao": payload_placares["teve_prorrogacao"],
        "teve_penaltis": payload_placares["teve_penaltis"],
        "exibicao_centro": payload_placares["exibicao_centro"],
        "placar": payload_placares["placar"],
        "home_score": payload_placares["home_score"],
        "away_score": payload_placares["away_score"],
        "placar_90": payload_placares["placar_90"],
        "placar_90_min": payload_placares["placar_90_min"],
        "home_score_90": payload_placares["home_score_90"],
        "away_score_90": payload_placares["away_score_90"],
        "placar_prorrogacao": payload_placares["placar_prorrogacao"],
        "prorrogacao_home_score": payload_placares["prorrogacao_home_score"],
        "prorrogacao_away_score": payload_placares["prorrogacao_away_score"],
        "placar_penaltis": payload_placares["placar_penaltis"],
        "penaltis_home_score": payload_placares["penaltis_home_score"],
        "penaltis_away_score": payload_placares["penaltis_away_score"],
        "cobrancas_penaltis": payload_placares["cobrancas_penaltis"],
        "total_gols": dados_gols["total_gols"],
        "gols": dados_gols["gols"],
        "goals": dados_gols["goals"],
        "gols_mandante": dados_gols["gols_mandante"],
        "gols_visitante": dados_gols["gols_visitante"],
        "resumo_gols": dados_gols["resumo_gols"],
        "details": f"Mundial de Clubes • {local_partida} • {info_dia['texto_chamada']}",
    }


def obter_dados_mundial(forcar_atualizacao: bool = False) -> Dict[str, Any]:
    agora_ts = time.monotonic()
    if (
        not forcar_atualizacao
        and _CACHE_MUNDIAL["data"] is not None
        and (agora_ts - float(_CACHE_MUNDIAL["timestamp"])) < CACHE_TTL_SEGUNDOS
    ):
        return _CACHE_MUNDIAL["data"]

    agora = datetime.now(TZ_SAO_PAULO)
    dados_live = _consultar_fonte_ao_vivo_proximo_jogo()
    proximo_jogo = _montar_proximo_jogo(agora, dados_live=dados_live)
    jogo_palmeiras_mamelodi = _montar_jogo_palmeiras_mamelodi_encerrado(agora)
    jogo_toluca = _montar_jogo_toluca_encerrado(agora)

    todos_jogos = [proximo_jogo, jogo_palmeiras_mamelodi, jogo_toluca]
    agendados = [j for j in todos_jogos if j.get("aba") == "agendados"]
    ao_vivo = [j for j in todos_jogos if j.get("aba") == "ao_vivo"]
    encerrados = [j for j in todos_jogos if j.get("aba") == "encerrados"]

    payload = {
        "campeonato": "Mundial de Clubes",
        "competicao_slug": "mundial-de-clubes",
        "atualizado_em": agora.isoformat(),
        "intervalo_polling_segundos": 10,
        "cache_ttl_segundos": CACHE_TTL_SEGUNDOS,
        "proximo_jogo": proximo_jogo,
        "jogos": todos_jogos,
        "matches": todos_jogos,
        "abas": {
            "agendados": agendados,
            "ao_vivo": ao_vivo,
            "encerrados": encerrados,
        },
        "competicoes_2027": COMPETICOES_2027_ENGATILHADAS,
    }

    _CACHE_MUNDIAL["timestamp"] = agora_ts
    _CACHE_MUNDIAL["data"] = payload
    return payload


def obter_jogos_por_competicao(sport: str = "mundial-de-clubes", forcar_atualizacao: bool = False) -> Dict[str, Any]:
    slug = _normalizar_slug_competicao(sport)
    if slug == "mundial-de-clubes":
        return obter_dados_mundial(forcar_atualizacao=forcar_atualizacao)

    if slug in COMPETICOES_2027_ENGATILHADAS:
        agora = datetime.now(TZ_SAO_PAULO)
        comp = COMPETICOES_2027_ENGATILHADAS[slug]
        return {
            "campeonato": comp["nome"],
            "competicao_slug": slug,
            "temporada": comp["temporada"],
            "ativo": comp["ativo"],
            "atualizado_em": agora.isoformat(),
            "jogos": list(comp["jogos"]),
            "matches": list(comp["jogos"]),
            "abas": {"agendados": [], "ao_vivo": [], "encerrados": []},
        }

    return obter_dados_mundial(forcar_atualizacao=forcar_atualizacao)


def limpar_cache_mundial() -> None:
    _CACHE_MUNDIAL["timestamp"] = 0.0
    _CACHE_MUNDIAL["data"] = None


class SportsService:
    @classmethod
    def fetch_sport_data(cls, sport_name: str, forcar_atualizacao: bool = False) -> List[Dict[str, Any]]:
        dados = obter_jogos_por_competicao(sport=sport_name, forcar_atualizacao=forcar_atualizacao)
        jogos = dados.get("jogos") or []
        return list(jogos) if isinstance(jogos, list) else []
