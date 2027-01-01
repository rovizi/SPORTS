from __future__ import annotations

import asyncio
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

TZ_BRT = ZoneInfo("America/Sao_Paulo")

ESPN_BASE_URL = (
    os.getenv("ESPN_API_BASE_URL")
    or "https://site.api.espn.com/apis/site/v2/sports/soccer"
).rstrip("/")

ESPN_LEAGUES_POR_SLUG: Dict[str, List[str]] = {
    "supercopa": [
        s.strip()
        for s in (os.getenv("ESPN_SUPERCOPA_LEAGUES") or "bra.super_cup,bra.1").split(",")
        if s.strip()
    ],
    "recopa": [
        s.strip()
        for s in (os.getenv("ESPN_RECOPA_LEAGUES") or "conmebol.recopa,conmebol.libertadores").split(",")
        if s.strip()
    ],
}

ESCUDOS_CLUBES: Dict[str, str] = {
    "flamengo": "https://i.postimg.cc/263CwVP2/flamengo-logo-0.png",
    "cr flamengo": "https://i.postimg.cc/263CwVP2/flamengo-logo-0.png",
    "clube de regatas do flamengo": "https://i.postimg.cc/263CwVP2/flamengo-logo-0.png",
    "palmeiras": "https://i.postimg.cc/9QJMY5r8/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "sociedade esportiva palmeiras": "https://i.postimg.cc/9QJMY5r8/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "boca juniors": "https://ssl.gstatic.com/onebox/media/sports/logos/optimized/t9-0G0M0y3x6k1l6l7h_500x500.png",
    "ca boca juniors": "https://ssl.gstatic.com/onebox/media/sports/logos/optimized/t9-0G0M0y3x6k1l6l7h_500x500.png",
    "everton": "https://i.postimg.cc/44085LXp/Everton-De-Vina-Del-Mar.png",
    "everton de viña del mar": "https://i.postimg.cc/44085LXp/Everton-De-Vina-Del-Mar.png",
    "everton cd": "https://i.postimg.cc/44085LXp/Everton-De-Vina-Del-Mar.png",
    "melgar": "https://i.postimg.cc/tRSg49Jx/FBC-Melgar-de-Arequipa-svg.webp",
    "fbc melgar": "https://i.postimg.cc/tRSg49Jx/FBC-Melgar-de-Arequipa-svg.webp",
    "melgar de arequipa": "https://i.postimg.cc/tRSg49Jx/FBC-Melgar-de-Arequipa-svg.webp",
}

JOGOS_SUPERCOPA_2027: List[Dict[str, Any]] = [
    {
        "id": "supercopa-2027-final",
        "name": "Flamengo vs Palmeiras",
        "competicao": "Supercopa Rei",
        "fase": "Final",
        "status_fase": "confirmada",
        "rodada": "Final",
        "permite_prorrogacao": True,
        "permite_penaltis": True,
        "data_hora": "2027-01-24T16:00:00-03:00",
        "data_texto": "24/01/2027 - 16:00",
        "estadio": "Arena Elo Mané Garrincha, Brasília - DF",
        "mandante": "Flamengo",
        "visitante": "Palmeiras",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "minuto": None,
        "periodo": None,
        "status": "agendado",
        "encerrado": False,
        "teve_prorrogacao": False,
        "foi_para_penaltis": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
]

JOGOS_RECOPA_2027: List[Dict[str, Any]] = [
    {
        "id": "recopa-2027-ida",
        "name": "Boca Juniors vs Palmeiras",
        "competicao": "Recopa Sul-Americana",
        "fase": "Ida",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "permite_prorrogacao": True,
        "permite_penaltis": False,
        "data_hora": "2027-02-18T21:30:00-03:00",
        "data_texto": "18/02/2027 - 21:30",
        "estadio": "La Bombonera, Buenos Aires",
        "mandante": "Boca Juniors",
        "visitante": "Palmeiras",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "minuto": None,
        "periodo": None,
        "status": "agendado",
        "encerrado": False,
        "teve_prorrogacao": False,
        "foi_para_penaltis": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "recopa-2027-volta",
        "name": "Palmeiras vs Boca Juniors",
        "competicao": "Recopa Sul-Americana",
        "fase": "Volta",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "permite_prorrogacao": True,
        "permite_penaltis": True,
        "data_hora": "2027-02-25T21:30:00-03:00",
        "data_texto": "25/02/2027 - 21:30",
        "estadio": "Nubank Parque, São Paulo - SP",
        "mandante": "Palmeiras",
        "visitante": "Boca Juniors",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "minuto": None,
        "periodo": None,
        "status": "agendado",
        "encerrado": False,
        "teve_prorrogacao": False,
        "foi_para_penaltis": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
]

ALIAS_COMPETICOES: Dict[str, str] = {
    "supercopa": "supercopa",
    "supercopa-rei": "supercopa",
    "supercopa-do-brasil": "supercopa",
    "supercopa-2027": "supercopa",
    "recopa": "recopa",
    "recopa-sul-americana": "recopa",
    "recopa-2027": "recopa",
}

NOMES_COMPETICOES: Dict[str, str] = {
    "supercopa": "Supercopa Rei",
    "recopa": "Recopa Sul-Americana",
}

STATUS_ENCERRADOS_FONTE = {
    "encerrado",
    "finalizado",
    "ft",
    "aet",
    "pen",
    "encerrado_prorrogacao",
    "encerrado_penaltis",
    "status_final",
    "status_full_time",
    "status_final_pen",
    "status_final_aet",
}


def _normalizar_clube(nome: Optional[str]) -> str:
    return (nome or "").strip().lower()


def _obter_escudo(nome: Optional[str], fallback_espn: Optional[str] = None) -> Optional[str]:
    chave = _normalizar_clube(nome)
    if chave in ESCUDOS_CLUBES:
        return ESCUDOS_CLUBES[chave]
    return fallback_espn


def _parse_iso_brt(valor: Optional[str]) -> Optional[datetime]:
    if not valor:
        return None
    texto = valor.replace("Z", "+00:00")
    dt = datetime.fromisoformat(texto)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=TZ_BRT)
    return dt.astimezone(TZ_BRT)


def _extrair_minuto_base(minuto: Any) -> Tuple[Optional[int], bool, str]:
    if minuto is None:
        return (None, False, "")
    texto = str(minuto).strip()
    if not texto:
        return (None, False, "")
    tem_acrescimo = "+" in texto
    base_str = texto.split("+")[0].replace("'", "").strip()
    try:
        return (int(base_str), tem_acrescimo, texto)
    except ValueError:
        return (None, tem_acrescimo, texto)


def _classificar_por_minuto_e_periodo(
    minuto: Any,
    periodo: Optional[str],
    status_raw: str,
) -> Tuple[str, str, str, bool, bool]:
    p = (periodo or status_raw or "").strip().lower()
    min_num, tem_acrescimo, texto_min = _extrair_minuto_base(minuto)

    if p in {"penaltis", "penalties", "shootout", "status_shootout"}:
        rotulo = f"Pênaltis ({texto_min})" if texto_min else "Disputa de pênaltis"
        return ("ao_vivo", rotulo, "#EAB308", False, True)

    if p in {"intervalo", "ht", "status_halftime"}:
        return ("ao_vivo", "Intervalo em descanso", "#EAB308", False, False)

    if p in {"prorrogacao", "extra_time", "et", "et1", "et2"}:
        if min_num is not None:
            if min_num <= 105:
                rotulo = "Acréscimos 1ºT Prorr." if tem_acrescimo else "1º Tempo Prorr."
            else:
                rotulo = "Acréscimos 2ºT Prorr." if tem_acrescimo else "2º Tempo Prorr."
        else:
            rotulo = "Acréscimos Prorr." if tem_acrescimo else "Prorrogação"
        return ("ao_vivo", rotulo, "#16A34A", True, False)

    if p in {"1t", "primeiro_tempo", "1h"}:
        if min_num is not None and min_num > 45:
            return ("ao_vivo", "Acréscimos 1ºT", "#16A34A", False, False)
        rotulo = "Acréscimos 1ºT" if tem_acrescimo else "1º Tempo"
        return ("ao_vivo", rotulo, "#16A34A", False, False)

    if p in {"2t", "segundo_tempo", "2h"}:
        if min_num is not None and min_num > 90:
            return ("ao_vivo", "Acréscimos 2ºT", "#16A34A", False, False)
        rotulo = "Acréscimos 2ºT" if tem_acrescimo else "2º Tempo"
        return ("ao_vivo", rotulo, "#16A34A", False, False)

    if min_num is not None:
        if min_num <= 45:
            rotulo = "Acréscimos 1ºT" if tem_acrescimo else "1º Tempo"
            return ("ao_vivo", rotulo, "#16A34A", False, False)
        if min_num <= 90:
            rotulo = "Acréscimos 2ºT" if tem_acrescimo else "2º Tempo"
            return ("ao_vivo", rotulo, "#16A34A", False, False)
        if min_num <= 120:
            rotulo = "Acréscimos Prorr." if tem_acrescimo else "Prorrogação"
            return ("ao_vivo", rotulo, "#16A34A", True, False)
        return ("ao_vivo", "Pênaltis", "#EAB308", False, True)

    if p in {"acrescimos", "stoppage"}:
        return ("ao_vivo", "Nos acréscimos", "#16A34A", False, False)

    return ("ao_vivo", "Em andamento", "#16A34A", False, False)


def _normalizar_gol(gol: Dict[str, Any], mandante: str, visitante: str) -> Dict[str, Any]:
    jogador = (
        gol.get("jogador")
        or gol.get("autor")
        or gol.get("player")
        or gol.get("scorer")
        or ""
    )
    time_raw = gol.get("time") or gol.get("clube") or gol.get("team") or ""
    lado = gol.get("lado")
    if not lado and time_raw:
        t_norm = _normalizar_clube(time_raw)
        if t_norm == _normalizar_clube(mandante):
            lado = "mandante"
        elif t_norm == _normalizar_clube(visitante):
            lado = "visitante"

    minuto_raw = gol.get("minuto") or gol.get("minute")
    min_num, tem_acrescimo, _ = _extrair_minuto_base(minuto_raw)
    periodo_raw = gol.get("periodo") or gol.get("half")
    if not periodo_raw and min_num is not None:
        if min_num <= 45:
            periodo_raw = "1t"
        elif min_num <= 90:
            periodo_raw = "2t"
        else:
            periodo_raw = "prorrogacao"

    return {
        "jogador": jogador,
        "autor": jogador,
        "time": time_raw,
        "lado": lado,
        "minuto": minuto_raw,
        "minuto_base": min_num,
        "acrescimo": tem_acrescimo,
        "periodo": periodo_raw or "tempo_normal",
        "tipo": gol.get("tipo") or ("contra" if gol.get("gol_contra") else "normal"),
    }


def _normalizar_cartao(cartao: Dict[str, Any], cor: str) -> Dict[str, Any]:
    jogador = (
        cartao.get("jogador")
        or cartao.get("autor")
        or cartao.get("player")
        or ""
    )
    return {
        "jogador": jogador,
        "time": cartao.get("time") or cartao.get("clube") or cartao.get("team") or "",
        "minuto": cartao.get("minuto") or cartao.get("minute"),
        "cor": cor,
    }


def _normalizar_penaltis(penaltis: Any) -> Optional[Dict[str, Any]]:
    if not penaltis:
        return None
    if isinstance(penaltis, dict):
        mandante = penaltis.get("mandante")
        visitante = penaltis.get("visitante")
        score_text = penaltis.get("score_text") or penaltis.get("placar_penaltis")
        if not score_text and mandante is not None and visitante is not None:
            score_text = f"{mandante} x {visitante}"
        vencedor = penaltis.get("vencedor")
        if not vencedor and mandante is not None and visitante is not None and mandante != visitante:
            vencedor = "mandante" if mandante > visitante else "visitante"
        return {
            "mandante": mandante,
            "visitante": visitante,
            "score_text": score_text,
            "placar_penaltis": score_text,
            "vencedor": vencedor,
            "cobrancas": penaltis.get("cobrancas") or [],
        }
    return {"score_text": str(penaltis), "placar_penaltis": str(penaltis)}


def _mapear_evento_espn(ev: Dict[str, Any], slug: str, fallback_base: Dict[str, Any]) -> Dict[str, Any]:
    competitions = ev.get("competitions") or []
    comp = competitions[0] if competitions else {}
    competitors = comp.get("competitors") or []

    home = next((c for c in competitors if c.get("homeAway") == "home"), competitors[0] if competitors else {})
    away = next((c for c in competitors if c.get("homeAway") == "away"), competitors[1] if len(competitors) > 1 else {})

    home_team = home.get("team") or {}
    away_team = away.get("team") or {}
    mandante = home_team.get("shortDisplayName") or home_team.get("displayName") or fallback_base["mandante"]
    visitante = away_team.get("shortDisplayName") or away_team.get("displayName") or fallback_base["visitante"]

    status_obj = comp.get("status") or ev.get("status") or {}
    status_type = status_obj.get("type") or {}
    state_espn = (status_type.get("state") or "").lower()
    name_espn = (status_type.get("name") or "").lower()
    completed_espn = bool(status_type.get("completed"))

    periodo_num = status_obj.get("period")
    relogio = status_obj.get("displayClock")
    minuto_num, _, _ = _extrair_minuto_base(relogio)

    pen_m = int(home["shootoutScore"]) if str(home.get("shootoutScore", "")).isdigit() else None
    pen_v = int(away["shootoutScore"]) if str(away.get("shootoutScore", "")).isdigit() else None
    permite_penaltis = bool(fallback_base["permite_penaltis"])
    penaltis = (
        {"mandante": pen_m, "visitante": pen_v}
        if (permite_penaltis and (pen_m is not None or pen_v is not None))
        else None
    )

    if completed_espn or name_espn in STATUS_ENCERRADOS_FONTE:
        status_raw = "encerrado"
        encerrado = True
    elif name_espn == "status_halftime":
        status_raw = "intervalo"
        encerrado = False
    elif name_espn == "status_shootout" and permite_penaltis:
        status_raw = "penaltis"
        encerrado = False
    elif state_espn == "in":
        if periodo_num in {3, 4}:
            status_raw = "prorrogacao"
        elif periodo_num == 1:
            status_raw = "1t"
        elif periodo_num == 2:
            status_raw = "2t"
        else:
            status_raw = "ao_vivo"
        encerrado = False
    else:
        status_raw = "agendado"
        encerrado = False

    placar_m = int(home["score"]) if str(home.get("score", "")).isdigit() else None
    placar_v = int(away["score"]) if str(away.get("score", "")).isdigit() else None

    gols: List[Dict[str, Any]] = []
    amarelos: List[Dict[str, Any]] = []
    vermelhos: List[Dict[str, Any]] = []

    team_map = {
        str(home_team.get("id")): mandante,
        str(away_team.get("id")): visitante,
    }

    for det in comp.get("details") or []:
        tipo_txt = ((det.get("type") or {}).get("text") or "").lower()
        clock_txt = (det.get("clock") or {}).get("displayValue")
        athletes = det.get("athletesInvolved") or []
        jogador = (athletes[0].get("displayName") if athletes else "") or ""
        team_id = str(((det.get("team") or {}).get("id")) or "")
        clube = team_map.get(team_id, "")
        lado = "mandante" if team_id == str(home_team.get("id")) else ("visitante" if team_id == str(away_team.get("id")) else None)

        if det.get("scoringPlay") or "goal" in tipo_txt or "gol" in tipo_txt:
            es_contra = "own" in tipo_txt or "contra" in tipo_txt
            gols.append({
                "jogador": jogador,
                "time": clube,
                "lado": lado,
                "minuto": clock_txt,
                "periodo": "prorrogacao" if det.get("period", {}).get("number") in {3, 4} else "tempo_normal",
                "tipo": "contra" if es_contra else "normal",
            })
        elif "yellow" in tipo_txt or "amarelo" in tipo_txt:
            amarelos.append({"jogador": jogador, "time": clube, "minuto": clock_txt})
        elif "red" in tipo_txt or "vermelho" in tipo_txt:
            vermelhos.append({"jogador": jogador, "time": clube, "minuto": clock_txt})

    if (placar_m is None or placar_v is None) and gols and status_raw != "agendado":
        calc_m = 0
        calc_v = 0
        for g in gols:
            lado = g.get("lado")
            contra = g.get("tipo") == "contra"
            if lado == "mandante":
                if contra:
                    calc_v += 1
                else:
                    calc_m += 1
            elif lado == "visitante":
                if contra:
                    calc_m += 1
                else:
                    calc_v += 1
        placar_m = calc_m
        placar_v = calc_v

    data_iso = ev.get("date") or fallback_base["data_hora"]
    dt_brt = _parse_iso_brt(data_iso)
    data_texto = dt_brt.strftime("%d/%m/%Y - %H:%M") if dt_brt else fallback_base["data_texto"]
    periodo_mapa = {1: "1t", 2: "2t", 3: "prorrogacao", 4: "prorrogacao"}

    vencedor_tempo_normal: Optional[str] = None
    if placar_m is not None and placar_v is not None and placar_m != placar_v:
        vencedor_tempo_normal = "mandante" if placar_m > placar_v else "visitante"

    return {
        "id": ev.get("id") or fallback_base["id"],
        "name": f"{mandante} vs {visitante}",
        "competicao": NOMES_COMPETICOES.get(slug, fallback_base["competicao"]),
        "fase": fallback_base["fase"],
        "status_fase": "confirmada",
        "rodada": fallback_base["rodada"],
        "permite_prorrogacao": fallback_base["permite_prorrogacao"],
        "permite_penaltis": permite_penaltis,
        "data_hora": data_iso,
        "data_texto": data_texto,
        "estadio": ((comp.get("venue") or {}).get("fullName")) or fallback_base["estadio"],
        "mandante": mandante,
        "visitante": visitante,
        "escudo_mandante": _obter_escudo(mandante, home_team.get("logo")),
        "escudo_visitante": _obter_escudo(visitante, away_team.get("logo")),
        "placar_mandante": placar_m,
        "placar_visitante": placar_v,
        "placar": f"{placar_m} - {placar_v}" if (placar_m is not None and placar_v is not None) else "vs",
        "vencedor": vencedor_tempo_normal,
        "minuto": minuto_num if minuto_num is not None else relogio,
        "periodo": periodo_mapa.get(periodo_num),
        "status": status_raw,
        "encerrado": encerrado,
        "teve_prorrogacao": bool(periodo_num in {3, 4} or name_espn == "status_final_aet"),
        "foi_para_penaltis": bool(penaltis or name_espn in {"status_shootout", "status_final_pen"}),
        "gols": gols,
        "cartoes_amarelos": amarelos,
        "cartoes_vermelhos": vermelhos,
        "penaltis": penaltis,
    }


class SportsService:
    POLLING_SEGUNDOS = 30
    _cache_jogos: Dict[str, List[Dict[str, Any]]] = {}
    _polling_task: Optional[asyncio.Task] = None

    @classmethod
    def _normalizar_slug(cls, sport: str) -> str:
        chave = (sport or "").strip().lower()
        return ALIAS_COMPETICOES.get(chave, chave)

    @classmethod
    def _buscar_espn(cls, slug: str) -> List[Dict[str, Any]]:
        leagues = ESPN_LEAGUES_POR_SLUG.get(slug) or []
        bases = JOGOS_SUPERCOPA_2027 if slug == "supercopa" else JOGOS_RECOPA_2027
        resultados: List[Dict[str, Any]] = []

        for league in leagues:
            url = f"{ESPN_BASE_URL}/{league}/scoreboard"
            req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "SportsAPI/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=8) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError):
                continue

            events = payload.get("events") or []
            for ev in events:
                titulo = (ev.get("name") or "").lower()
                if slug == "supercopa" and ("flamengo" in titulo and "palmeiras" in titulo):
                    resultados.append(_mapear_evento_espn(ev, slug, bases[0]))
                elif slug == "recopa" and ("palmeiras" in titulo and "boca" in titulo):
                    base_idx = 1 if len(resultados) > 0 else 0
                    resultados.append(_mapear_evento_espn(ev, slug, bases[min(base_idx, len(bases) - 1)]))

            if resultados:
                break

        return resultados

    @classmethod
    def buscar_fonte_externa(cls, sport: str) -> List[Dict[str, Any]]:
        slug = cls._normalizar_slug(sport)
        jogos_espn = cls._buscar_espn(slug)
        if jogos_espn:
            return jogos_espn
        if slug in cls._cache_jogos and cls._cache_jogos[slug]:
            return [dict(item) for item in cls._cache_jogos[slug]]
        if slug == "supercopa":
            return [dict(item) for item in JOGOS_SUPERCOPA_2027]
        if slug == "recopa":
            return [dict(item) for item in JOGOS_RECOPA_2027]
        return []

    @classmethod
    def _obter_jogos_sincronos(cls, slug: str) -> List[Dict[str, Any]]:
        if slug in cls._cache_jogos and cls._cache_jogos[slug]:
            return [dict(item) for item in cls._cache_jogos[slug]]
        jogos = cls.buscar_fonte_externa(slug)
        cls._cache_jogos[slug] = [dict(item) for item in jogos]
        return jogos

    @classmethod
    def enriquecer_jogo(cls, jogo: Dict[str, Any], agora: Optional[datetime] = None) -> Dict[str, Any]:
        now = (agora or datetime.now(TZ_BRT)).astimezone(TZ_BRT)
        item = dict(jogo)

        mandante = item.get("mandante") or ""
        visitante = item.get("visitante") or ""
        escudo_mandante = _obter_escudo(mandante, item.get("escudo_mandante"))
        escudo_visitante = _obter_escudo(visitante, item.get("escudo_visitante"))

        item["escudo_mandante"] = escudo_mandante
        item["escudo_visitante"] = escudo_visitante
        item["home_logo"] = escudo_mandante
        item["away_logo"] = escudo_visitante

        gols_raw = item.get("gols") or []
        gols = [_normalizar_gol(g, mandante, visitante) for g in gols_raw if isinstance(g, dict)]

        amarelos_raw = item.get("cartoes_amarelos") or []
        vermelhos_raw = item.get("cartoes_vermelhos") or []
        amarelos = [_normalizar_cartao(c, "amarelo") for c in amarelos_raw if isinstance(c, dict)]
        vermelhos = [_normalizar_cartao(c, "vermelho") for c in vermelhos_raw if isinstance(c, dict)]

        permite_prorrogacao = bool(item.get("permite_prorrogacao", True))
        permite_penaltis = bool(item.get("permite_penaltis", True))
        penaltis = _normalizar_penaltis(item.get("penaltis")) if permite_penaltis else None

        status_raw = (item.get("status") or "agendado").strip().lower()
        encerrado_fonte = bool(item.get("encerrado")) or (status_raw in STATUS_ENCERRADOS_FONTE)
        inicio = _parse_iso_brt(item.get("data_hora"))

        teve_prorrogacao = bool(
            permite_prorrogacao
            and (
                item.get("teve_prorrogacao")
                or status_raw in {"prorrogacao", "extra_time", "et", "aet", "encerrado_prorrogacao"}
                or any((g.get("periodo") == "prorrogacao") for g in gols)
            )
        )
        foi_para_penaltis = bool(
            permite_penaltis
            and (
                item.get("foi_para_penaltis")
                or penaltis is not None
                or status_raw in {"penaltis", "penalties", "pen", "encerrado_penaltis"}
            )
        )

        em_prorrogacao = False
        em_penaltis = False

        if encerrado_fonte:
            status_final = "encerrado"
            if foi_para_penaltis:
                tempo_jogo = "Encerrado (Pênaltis)"
            elif teve_prorrogacao:
                tempo_jogo = "Encerrado (Prorrogação)"
            else:
                tempo_jogo = item.get("tempo_jogo") or "Encerrado"
            cor_hex = "#64748B"
        elif status_raw in {"intervalo", "ht"}:
            status_final = "ao_vivo"
            tempo_jogo = "Intervalo em descanso"
            cor_hex = "#EAB308"
        elif (
            status_raw in {
                "ao_vivo",
                "live",
                "em_andamento",
                "1t",
                "primeiro_tempo",
                "1h",
                "2t",
                "segundo_tempo",
                "2h",
                "acrescimos",
                "stoppage",
                "prorrogacao",
                "extra_time",
                "et",
                "et1",
                "et2",
                "penaltis",
                "penalties",
                "shootout",
            }
            or item.get("minuto") is not None
            or (inicio is not None and now >= (inicio - timedelta(minutes=10)))
        ):
            status_final, tempo_jogo, cor_hex, em_prorrogacao, em_penaltis = (
                _classificar_por_minuto_e_periodo(
                    minuto=item.get("minuto"),
                    periodo=item.get("periodo"),
                    status_raw=status_raw,
                )
            )
            if not permite_prorrogacao:
                em_prorrogacao = False
            if not permite_penaltis:
                em_penaltis = False
            if item.get("tempo_jogo") and status_raw not in {"agendado", "live", "ao_vivo"}:
                tempo_jogo = item["tempo_jogo"]
        else:
            status_final = "agendado"
            tempo_jogo = "Agendado"
            cor_hex = "#38BDF8"

        placar_m = item.get("placar_mandante")
        placar_v = item.get("placar_visitante")
        if placar_m is not None and placar_v is not None:
            placar_texto = f"{placar_m} - {placar_v}"
        else:
            placar_texto = item.get("placar") or "vs"

        vencedor = item.get("vencedor")
        if not vencedor and placar_m is not None and placar_v is not None and placar_m != placar_v:
            vencedor = "mandante" if placar_m > placar_v else "visitante"
        if penaltis and penaltis.get("vencedor"):
            vencedor = penaltis["vencedor"]

        item.update(
            {
                "fonte": "espn",
                "status": status_final,
                "encerrado": status_final == "encerrado",
                "tempo_jogo": tempo_jogo,
                "cor_hex": cor_hex,
                "polling_segundos": cls.POLLING_SEGUNDOS,
                "placar": placar_texto,
                "vencedor": vencedor,
                "gols": gols,
                "total_gols": len(gols),
                "artilheiros_gols": [
                    {
                        "jogador": g["jogador"],
                        "time": g["time"],
                        "minuto": g["minuto"],
                        "periodo": g["periodo"],
                    }
                    for g in gols
                    if g.get("jogador")
                ],
                "cartoes_amarelos": amarelos,
                "cartoes_vermelhos": vermelhos,
                "tem_cartoes": bool(amarelos or vermelhos),
                "permite_prorrogacao": permite_prorrogacao,
                "permite_penaltis": permite_penaltis,
                "teve_prorrogacao": teve_prorrogacao,
                "foi_para_penaltis": foi_para_penaltis,
                "em_prorrogacao": em_prorrogacao,
                "em_penaltis": em_penaltis,
                "penaltis": penaltis,
                "penaltis_mandante": penaltis["mandante"] if penaltis else None,
                "penaltis_visitante": penaltis["visitante"] if penaltis else None,
                "placar_penaltis": penaltis["placar_penaltis"] if penaltis else None,
            }
        )
        return item

    @classmethod
    def listar_jogos(cls, sport: str, aba: Optional[str] = None) -> Dict[str, Any]:
        slug = cls._normalizar_slug(sport)
        jogos_brutos = cls._obter_jogos_sincronos(slug)
        jogos = [cls.enriquecer_jogo(j) for j in jogos_brutos]

        aba_norm = (aba or "").strip().lower()
        if aba_norm in {"agendado", "ao_vivo", "encerrado"}:
            filtrados = [j for j in jogos if j["status"] == aba_norm]
        else:
            filtrados = jogos

        return {
            "competicao": NOMES_COMPETICOES.get(slug, slug),
            "slug": slug,
            "fonte": "espn",
            "aba": aba_norm or "todos",
            "polling_segundos": cls.POLLING_SEGUNDOS,
            "total": len(filtrados),
            "contadores": {
                "todos": len(jogos),
                "agendado": sum(1 for j in jogos if j["status"] == "agendado"),
                "ao_vivo": sum(1 for j in jogos if j["status"] == "ao_vivo"),
                "encerrado": sum(1 for j in jogos if j["status"] == "encerrado"),
            },
            "partidas": filtrados,
        }

    @classmethod
    def obter_supercopa_2027(cls, aba: Optional[str] = None) -> Dict[str, Any]:
        return cls.listar_jogos(sport="supercopa", aba=aba)

    @classmethod
    def obter_recopa_2027(cls, aba: Optional[str] = None) -> Dict[str, Any]:
        return cls.listar_jogos(sport="recopa", aba=aba)

    @classmethod
    async def _loop_polling(cls, alvos: List[str]) -> None:
        while True:
            for slug in alvos:
                norm = cls._normalizar_slug(slug)
                cls._cache_jogos[norm] = cls.buscar_fonte_externa(norm)
            await asyncio.sleep(cls.POLLING_SEGUNDOS)

    @classmethod
    async def iniciar_polling_background(
        cls,
        alvos: Optional[List[str]] = None,
        intervalo_segundos: Optional[int] = None,
    ) -> None:
        if intervalo_segundos is not None:
            cls.POLLING_SEGUNDOS = max(5, int(intervalo_segundos))
        if cls._polling_task and not cls._polling_task.done():
            return
        lista = alvos or ["supercopa", "recopa"]
        cls._polling_task = asyncio.create_task(cls._loop_polling(lista))
