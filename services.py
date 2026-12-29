# -*- coding: utf-8 -*-

import asyncio
from datetime import datetime, timedelta, timezone
import json
import re
from typing import Any, Dict, List, Optional
import urllib.request
from zoneinfo import ZoneInfo

TZ_BR = ZoneInfo("America/Sao_Paulo")

ESPN_RECOPA_URL = "https://site.api.espn.com/apis/site/v2/sports/soccer/conmebol.recopa/scoreboard"

ESCUDOS_CLUBES: Dict[str, str] = {
    "santos": "https://i.postimg.cc/Ghnn4wZq/santos-fc.png",
    "everton": "https://i.postimg.cc/9X7vHmLD/Everton-FC-logo-2014.png",
    "everton de vina del mar": "https://i.postimg.cc/9X7vHmLD/Everton-FC-logo-2014.png",
    "melgar": "https://i.postimg.cc/v8vYNcd7/images.png",
    "real potosi": "https://i.postimg.cc/JnDrFqMG/i-(1).png",
    "real potosí": "https://i.postimg.cc/JnDrFqMG/i-(1).png",
    "deportivo la guaira": "https://i.postimg.cc/Bn3HT84H/ab91b23ef07b3cbc3d7cd77e75fc7367.png",
    "dlg": "https://i.postimg.cc/Bn3HT84H/ab91b23ef07b3cbc3d7cd77e75fc7367.png",
    "deportivo recoleta": "https://i.postimg.cc/Hsq3fsHG/22517.png",
    "recoleta": "https://i.postimg.cc/Hsq3fsHG/22517.png",
    "universidad catolica": "https://i.postimg.cc/vBTW4pMt/Escudo-universidad-catolica-chile.png",
    "universidad católica": "https://i.postimg.cc/vBTW4pMt/Escudo-universidad-catolica-chile.png",
    "universidad catolica equ": "https://i.postimg.cc/vBTW4pMt/Escudo-universidad-catolica-chile.png",
    "universidad catolica chile": "https://i.postimg.cc/vBTW4pMt/Escudo-universidad-catolica-chile.png",
    "coquimbo unido": "https://i.postimg.cc/rsKXYFTK/Coquimbo-Unido.png",
    "coquimbo": "https://i.postimg.cc/rsKXYFTK/Coquimbo-Unido.png",
    "america de cali": "https://i.postimg.cc/mg3qjF9V/32b80dede4853f5173e095aa1e3e65e8.png",
    "américa de cali": "https://i.postimg.cc/mg3qjF9V/32b80dede4853f5173e095aa1e3e65e8.png",
    "aucas": "https://i.postimg.cc/rwPkx42n/3.png",
    "sd aucas": "https://i.postimg.cc/rwPkx42n/3.png",
    "montevideo city torque": "https://i.postimg.cc/MGQhBrDr/6017.png",
    "city torque": "https://i.postimg.cc/MGQhBrDr/6017.png",
    "torque": "https://i.postimg.cc/MGQhBrDr/6017.png",
    "independiente rivadavia": "https://i.postimg.cc/DyhYZPmY/i.png",
    "independiente de rivadavia": "https://i.postimg.cc/DyhYZPmY/i.png",
    "rivadavia": "https://i.postimg.cc/DyhYZPmY/i.png",
    "sport huancayo": "https://i.postimg.cc/YqwqCZ1P/i-(2).png",
    "club sport huancayo": "https://i.postimg.cc/YqwqCZ1P/i-(2).png",
    "huancayo": "https://i.postimg.cc/YqwqCZ1P/i-(2).png",
    "botafogo": "https://i.postimg.cc/63L5p9wr/botafogo-2027.png",
    "bahia": "https://i.postimg.cc/4d8R2v7T/bahia-2027.png",
    "bragantino": "https://i.postimg.cc/8z3N7k1M/bragantino-2027.png",
    "red bull bragantino": "https://i.postimg.cc/8z3N7k1M/bragantino-2027.png",
    "cerro porteno": "https://i.postimg.cc/3k6B8n4D/cerro-porteno-2027.png",
    "nacional": "https://i.postimg.cc/CMb3vtb0/Club-Nacional-de-Football-logo-(2012-2018).png",
    "nacional uru": "https://i.postimg.cc/CMb3vtb0/Club-Nacional-de-Football-logo-(2012-2018).png",
    "nacional uruguai": "https://i.postimg.cc/CMb3vtb0/Club-Nacional-de-Football-logo-(2012-2018).png",
    "universidad de chile": "https://i.postimg.cc/9p2W4x8J/u-de-chile-2027.png",
    "alianza lima": "https://i.postimg.cc/0j9M2p5F/alianza-lima-2027.png",
    "penarol": "https://i.postimg.cc/4n922j6E/penarol-2027.png",
    "colocolo": "https://i.postimg.cc/3k6B8n4D/colo-colo-2027.png",
    "colo colo": "https://i.postimg.cc/3k6B8n4D/colo-colo-2027.png",
    "indepediente del valle": "https://i.postimg.cc/1v5T8r4N/idv-2027.png",
    "liga de quito": "https://i.postimg.cc/1v5T8r4N/ldu-2027.png",
    "ldu": "https://i.postimg.cc/1v5T8r4N/ldu-2027.png",
    "sporting cristal": "https://i.postimg.cc/3w6H1u8Z/the-strongest-2027.png",
    "barcelona sc": "https://i.postimg.cc/2g8X5v3K/barcelona-sc-2027.png",
    "barcelona": "https://i.postimg.cc/8b3Q6m1H/barcelona-sc-2027.png",
    "atletico nacional": "https://i.postimg.cc/CLvtQfL4/Atletico-Nacional.png",
    "atlético nacional": "https://i.postimg.cc/CLvtQfL4/Atletico-Nacional.png",
    "atletico nacional col": "https://i.postimg.cc/CLvtQfL4/Atletico-Nacional.png",
    "nacional col": "https://i.postimg.cc/CLvtQfL4/Atletico-Nacional.png",
    "the strongest": "https://i.postimg.cc/BQNNvWrF/escudo-oficial.png",
    "millonarios": "https://i.postimg.cc/9x2D4w7P/millonarios-2027.png",
    "bolivar": "https://i.postimg.cc/0m933k5Y/bolivar-2027.png",
    "boca juniors": "https://i.postimg.cc/pVJTTZGQ/Boca-escudo.png",
    "club atletico boca juniors": "https://i.postimg.cc/pVJTTZGQ/Boca-escudo.png",
    "club atlético boca juniors": "https://i.postimg.cc/pVJTTZGQ/Boca-escudo.png",
    "palmeiras": "https://i.postimg.cc/BQPVphrt/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "sociedade esportiva palmeiras": "https://i.postimg.cc/BQPVphrt/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
}

ESTADOS_VISUAL: Dict[str, Dict[str, str]] = {
    "agendado": {"cor_nome": "neutro", "cor_hex": "#64748B", "label_padrao": "Agendado"},
    "andamento": {"cor_nome": "verde", "cor_hex": "#16A34A", "label_padrao": "Em andamento"},
    "acrescimos": {"cor_nome": "verde", "cor_hex": "#16A34A", "label_padrao": "Nos acréscimos"},
    "intervalo": {"cor_nome": "amarelo", "cor_hex": "#EAB308", "label_padrao": "Intervalo em descanso"},
    "penaltis": {"cor_nome": "amarelo", "cor_hex": "#EAB308", "label_padrao": "Disputa de pênaltis"},
    "encerrado": {"cor_nome": "gelo", "cor_hex": "#E2E8F0", "label_padrao": "Encerrado"},
}

FASES_FINAIS_PENALTIS = {"semifinal", "semi", "final", "ida", "volta", "recopa"}


def _normalizar_chave_clube(nome: Optional[str]) -> str:
    if not nome:
        return ""
    return " ".join(str(nome).strip().lower().split())


def resolver_escudo(nome_clube: Optional[str]) -> Optional[str]:
    chave = _normalizar_chave_clube(nome_clube)
    if not chave:
        return None
    if chave in ESCUDOS_CLUBES and ESCUDOS_CLUBES[chave]:
        return ESCUDOS_CLUBES[chave]
    if "atletico nacional" in chave or "atlético nacional" in chave:
        return ESCUDOS_CLUBES["atletico nacional"]
    if "boca juniors" in chave:
        return ESCUDOS_CLUBES["boca juniors"]
    if "palmeiras" in chave:
        return ESCUDOS_CLUBES["palmeiras"]
    for candidato, url in ESCUDOS_CLUBES.items():
        if url and chave == candidato:
            return url
    return None


def _parse_inicio_br(raw: Dict[str, Any]) -> Optional[datetime]:
    inicio = raw.get("_inicio_dt") or raw.get("data_hora")
    if isinstance(inicio, datetime):
        dt = inicio
    elif isinstance(inicio, str) and inicio.strip():
        try:
            dt = datetime.fromisoformat(inicio.strip().replace("Z", "+00:00"))
        except ValueError:
            return None
    else:
        return None

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=TZ_BR)
    return dt.astimezone(TZ_BR)


def _permitir_penaltis(jogo: Dict[str, Any]) -> bool:
    if jogo.get("permite_penaltis") is True:
        return True
    competicao = str(jogo.get("competicao", "")).strip().lower()
    fase = str(jogo.get("fase", "")).strip().lower()
    rodada = str(jogo.get("rodada", "")).strip().lower()
    texto = f"{competicao} {fase} {rodada}"
    return any(chave in texto for chave in FASES_FINAIS_PENALTIS)


def _formatar_cronometro_e_periodo(
    relogio_raw: Optional[str],
    status_fonte: str,
    periodo_raw: Optional[str] = None,
) -> Dict[str, Any]:
    texto_base = f"{periodo_raw or ''} {relogio_raw or ''} {status_fonte or ''}".lower()
    min_match = re.search(r"(\d{1,3})(?:\s*\+\s*(\d{1,2}))?", str(relogio_raw or ""))

    periodo = None
    minuto_efetivo: Optional[int] = None
    acrescimo: Optional[int] = None
    em_acrescimos = False
    relogio_formatado: Optional[str] = None

    if min_match:
        base_min = int(min_match.group(1))
        extra_min = int(min_match.group(2)) if min_match.group(2) else 0

        if "extra" in texto_base or "prorrog" in texto_base or "aet" in texto_base or "et" in texto_base:
            if "2" in texto_base or base_min > 105:
                periodo = "2º T Prorrogação"
                minuto_efetivo = min(120, max(105, base_min + extra_min))
                if minuto_efetivo > 120:
                    acrescimo = minuto_efetivo - 120
                    em_acrescimos = True
                    relogio_formatado = f"120+{acrescimo}'"
                else:
                    relogio_formatado = f"{minuto_efetivo}'"
            else:
                periodo = "1º T Prorrogação"
                minuto_efetivo = min(105, max(90, base_min + extra_min))
                if minuto_efetivo > 105:
                    acrescimo = minuto_efetivo - 105
                    em_acrescimos = True
                    relogio_formatado = f"105+{acrescimo}'"
                else:
                    relogio_formatado = f"{minuto_efetivo}'"
        elif "2" in texto_base or status_fonte == "2t" or (45 < base_min <= 95):
            periodo = "2º Tempo"
            total = base_min + extra_min
            if total > 90 or extra_min > 0:
                acrescimo = extra_min if extra_min > 0 else total - 90
                em_acrescimos = True
                minuto_efetivo = 90 + acrescimo
                relogio_formatado = f"{minuto_efetivo}' (90+{acrescimo}')"
            else:
                minuto_efetivo = max(45, min(90, total))
                relogio_formatado = f"{minuto_efetivo}'"
        else:
            periodo = "1º Tempo"
            total = base_min + extra_min
            if total > 45 or extra_min > 0:
                acrescimo = extra_min if extra_min > 0 else total - 45
                em_acrescimos = True
                minuto_efetivo = 45 + acrescimo
                relogio_formatado = f"{minuto_efetivo}' (45+{acrescimo}')"
            else:
                minuto_efetivo = max(0, min(45, total))
                relogio_formatado = f"{minuto_efetivo}'"

    return {
        "periodo": periodo,
        "minuto": minuto_efetivo,
        "acrescimo": acrescimo,
        "em_acrescimos": em_acrescimos,
        "relogio_formatado": relogio_formatado,
    }


def _normalizar_penaltis(jogo: Dict[str, Any], encerrado: bool) -> Optional[Dict[str, Any]]:
    if not _permitir_penaltis(jogo):
        return None
    pen = jogo.get("penaltis")
    if not isinstance(pen, dict):
        return None

    home_p = pen.get("home") if pen.get("home") is not None else pen.get("mandante")
    away_p = pen.get("away") if pen.get("away") is not None else pen.get("visitante")
    if home_p is None and away_p is None:
        return None

    home_int = int(home_p or 0)
    away_int = int(away_p or 0)
    ativo = bool(pen.get("ativo", not encerrado))
    vencedor = pen.get("vencedor") or pen.get("winner")
    if encerrado and not vencedor and home_int != away_int:
        vencedor = jogo.get("mandante") if home_int > away_int else jogo.get("visitante")

    return {
        "ativo": ativo and not encerrado,
        "encerrado": encerrado,
        "mandante": home_int,
        "visitante": away_int,
        "home": home_int,
        "away": away_int,
        "score_text": f"{home_int} x {away_int}",
        "vencedor": vencedor,
    }


def enriquecer_jogo(raw: Dict[str, Any], agora_br: Optional[datetime] = None) -> Dict[str, Any]:
    agora = (agora_br or datetime.now(TZ_BR)).astimezone(TZ_BR)
    jogo = dict(raw)

    mandante = jogo.get("mandante") or jogo.get("home_team") or ""
    visitante = jogo.get("visitante") or jogo.get("away_team") or ""
    jogo["mandante"] = mandante
    jogo["visitante"] = visitante
    jogo["home_team"] = mandante
    jogo["away_team"] = visitante
    jogo["name"] = jogo.get("name") or f"{mandante} vs {visitante}".strip()
    jogo["match_label"] = jogo.get("match_label") or jogo["name"]

    escudo_mandante = (
        jogo.get("escudo_mandante")
        or jogo.get("home_logo")
        or resolver_escudo(mandante)
    )
    escudo_visitante = (
        jogo.get("escudo_visitante")
        or jogo.get("away_logo")
        or resolver_escudo(visitante)
    )
    jogo["escudo_mandante"] = escudo_mandante
    jogo["escudo_visitante"] = escudo_visitante
    jogo["home_logo"] = escudo_mandante
    jogo["away_logo"] = escudo_visitante

    estadio = (
        jogo.get("estadio")
        or jogo.get("venue")
        or jogo.get("local")
        or "Estádio a definir"
    )
    jogo["estadio"] = estadio
    jogo["local"] = estadio
    jogo["venue"] = estadio

    inicio_br = _parse_inicio_br(jogo)
    if inicio_br:
        data_str = inicio_br.strftime("%d/%m/%Y")
        horario_str = inicio_br.strftime("%H:%M")
        data_iso = inicio_br.strftime("%Y-%m-%d")

        if agora.date() == inicio_br.date():
            dia_label = "Hoje"
        elif (inicio_br - timedelta(hours=24)) <= agora < inicio_br:
            dia_label = "Amanhã"
        else:
            dia_label = data_str

        jogo["data_hora_local"] = inicio_br.isoformat()
        jogo["data_iso"] = data_iso
        jogo["data"] = data_str
        jogo["data_partida"] = data_str
        jogo["dia_label"] = dia_label
        jogo["rotulo_dia"] = dia_label
        jogo["horario"] = horario_str
        jogo["data_texto"] = jogo.get("data_texto") or f"{data_str} - {horario_str}"
        jogo["date"] = jogo["data_texto"]
        jogo["resumo_agenda"] = f"{dia_label} às {horario_str} • {estadio}"
    else:
        horario_fallback = str(jogo.get("horario") or "A definir")
        jogo["dia_label"] = str(jogo.get("dia_label") or "Data a definir")
        jogo["rotulo_dia"] = jogo["dia_label"]
        jogo["horario"] = horario_fallback
        jogo["resumo_agenda"] = f"{jogo['dia_label']} • {horario_fallback} • {estadio}"

    status_fonte = str(jogo.get("status_fonte") or jogo.get("status") or "").strip().lower()
    encerrado_fonte = bool(jogo.get("encerrado")) or status_fonte in {
        "encerrado",
        "finalizado",
        "ft",
        "full_time",
        "full-time",
    }
    intervalo_fonte = status_fonte in {"intervalo", "ht", "half_time", "half-time", "intervalo_et"}
    penaltis_norm = _normalizar_penaltis(jogo, encerrado=encerrado_fonte)
    penaltis_ativos = bool(
        not encerrado_fonte
        and (status_fonte in {"penaltis", "shootout", "penalties"} or (penaltis_norm and penaltis_norm["ativo"]))
    )

    relogio_raw = jogo.get("tempo_jogo") or jogo.get("clock")
    info_tempo = _formatar_cronometro_e_periodo(
        relogio_raw=relogio_raw,
        status_fonte=status_fonte,
        periodo_raw=jogo.get("periodo"),
    )

    prorrogacao_ativa = bool(
        not encerrado_fonte
        and not penaltis_ativos
        and (
            status_fonte in {"prorrogacao", "aet", "extra_time", "1t_et", "2t_et"}
            or (info_tempo["periodo"] and "Prorrogação" in info_tempo["periodo"])
        )
    )

    if encerrado_fonte:
        aba = "encerrado"
        estado_vis = "encerrado"
        tempo_label = (
            f"Encerrado (Pênaltis: {penaltis_norm['score_text']})"
            if penaltis_norm
            else "Encerrado"
        )
    elif penaltis_ativos:
        aba = "ao_vivo"
        estado_vis = "penaltis"
        tempo_label = (
            f"Pênaltis: {penaltis_norm['score_text']}"
            if penaltis_norm
            else "Disputa de pênaltis"
        )
    elif intervalo_fonte:
        aba = "ao_vivo"
        estado_vis = "intervalo"
        tempo_label = "Intervalo em descanso"
    else:
        entrou_janela_10m = False
        if inicio_br:
            entrou_janela_10m = agora >= (inicio_br - timedelta(minutes=10))

        em_andamento_fonte = prorrogacao_ativa or status_fonte in {
            "ao_vivo",
            "ao vivo",
            "live",
            "in_progress",
            "1t",
            "2t",
            "acrescimos",
            "penaltis",
            "prorrogacao",
        }

        if entrou_janela_10m or em_andamento_fonte:
            aba = "ao_vivo"
            if info_tempo["em_acrescimos"]:
                estado_vis = "acrescimos"
                tempo_label = f"Nos acréscimos • {info_tempo['relogio_formatado']}"
            elif prorrogacao_ativa:
                estado_vis = "andamento"
                parte = info_tempo["periodo"] or "Prorrogação"
                tempo_label = f"Em prorrogação • {parte}"
            else:
                estado_vis = "andamento"
                if info_tempo["relogio_formatado"]:
                    tempo_label = info_tempo["relogio_formatado"]
                elif relogio_raw:
                    tempo_label = str(relogio_raw)
                elif inicio_br and agora < inicio_br:
                    tempo_label = "Começa em até 10 min"
                else:
                    tempo_label = "Ao vivo"
        else:
            aba = "agendado"
            estado_vis = "agendado"
            tempo_label = "Agendado"

    visual = ESTADOS_VISUAL[estado_vis]
    jogo["status"] = aba
    jogo["aba"] = aba
    jogo["estado_partida"] = estado_vis
    jogo["periodo"] = info_tempo["periodo"]
    jogo["minuto_jogo"] = info_tempo["minuto"]
    jogo["acrescimos_minutos"] = info_tempo["acrescimo"]
    jogo["acrescimos"] = info_tempo["acrescimo"] or 0
    jogo["em_acrescimos"] = info_tempo["em_acrescimos"]
    jogo["em_prorrogacao"] = prorrogacao_ativa
    jogo["teve_prorrogacao"] = bool(jogo.get("teve_prorrogacao") or prorrogacao_ativa)
    jogo["teve_penaltis"] = bool(jogo.get("teve_penaltis") or penaltis_norm)
    jogo["tempo_jogo"] = tempo_label
    jogo["cronometro"] = info_tempo["relogio_formatado"] or (str(relogio_raw) if relogio_raw else None)
    jogo["cor_status"] = visual["cor_nome"]
    jogo["cor_hex"] = visual["cor_hex"]
    jogo["ao_vivo"] = aba == "ao_vivo"
    jogo["encerrado"] = aba == "encerrado"
    jogo["intervalo_polling_segundos"] = 30

    gols_mandante = jogo.get("placar_mandante")
    gols_visitante = jogo.get("placar_visitante")
    if gols_mandante is not None and gols_visitante is not None:
        jogo["placar"] = f"{gols_mandante} x {gols_visitante}"
        jogo["score"] = jogo["placar"]
        jogo["home_score"] = int(gols_mandante)
        jogo["away_score"] = int(gols_visitante)
    else:
        jogo["placar"] = jogo.get("placar") or "vs"
        jogo["score"] = jogo["score"] if jogo.get("score") else jogo["placar"]
        jogo["home_score"] = 0
        jogo["away_score"] = 0

    gols = list(jogo.get("gols") or [])
    jogo["gols"] = gols
    jogo["goals"] = gols
    jogo["total_gols"] = len(gols)
    jogo["ultimo_gol"] = gols[-1] if gols else None
    jogo["gols_penaltis"] = penaltis_norm["score_text"] if penaltis_norm else None
    jogo["placar_penaltis"] = penaltis_norm["score_text"] if penaltis_norm else None
    jogo["penaltis_home_score"] = penaltis_norm["home"] if penaltis_norm else None
    jogo["penaltis_away_score"] = penaltis_norm["away"] if penaltis_norm else None
    jogo["penaltis"] = penaltis_norm

    amarelos = [c for c in (jogo.get("cartoes_amarelos") or []) if c]
    vermelhos = [c for c in (jogo.get("cartoes_vermelhos") or []) if c]
    jogo["cartoes_amarelos"] = amarelos
    jogo["cartoes_vermelhos"] = vermelhos
    jogo["tem_cartoes"] = bool(amarelos or vermelhos)

    return jogo


JOGOS_RECOPA_2027: List[Dict[str, Any]] = [
    {
        "id": "recopa-2027-ida",
        "name": "Boca Juniors vs Palmeiras",
        "competicao": "Recopa Sul-Americana",
        "fase": "Ida",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "permite_prorrogacao": True,
        "permite_penaltis": True,
        "data_hora": "2027-02-18T21:30:00-03:00",
        "data_texto": "18/02/2027 - 21:30",
        "estadio": "La Bombonera, Buenos Aires",
        "mandante": "Boca Juniors",
        "visitante": "Palmeiras",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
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
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
]

JOGOS_BASE_LIBERTADORES_2027: List[Dict[str, Any]] = [
    {
        "id": "pre-lib-2027-1f-01-ida",
        "fase": "1ª Fase",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "data_hora": "2027-02-02T21:30:00-03:00",
        "data_texto": "02/02/2027 - 21:30",
        "estadio": "Estádio Víctor Agustín Ugarte, Potosí - Bolívia",
        "mandante": "Real Potosí",
        "visitante": "Melgar",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-1f-01-volta",
        "fase": "1ª Fase",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "data_hora": "2027-02-09T19:30:00-03:00",
        "data_texto": "09/02/2027 - 19:30",
        "estadio": "Estádio Monumental UNSA, Arequipa - Peru",
        "mandante": "Melgar",
        "visitante": "Real Potosí",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-1f-02-ida",
        "fase": "1ª Fase",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "data_hora": "2027-02-04T20:30:00-03:00",
        "data_texto": "04/02/2027 - 20:30",
        "estadio": "Estádio Olímpico U.C.V., Caracas - Venezuela",
        "mandante": "Deportivo La Guaira",
        "visitante": "Nacional",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-1f-02-volta",
        "fase": "1ª Fase",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "data_hora": "2027-02-11T21:30:00-03:00",
        "data_texto": "11/02/2027 - 21:30",
        "estadio": "Estádio Gran Parque Central, Montevidéu - Uruguai",
        "mandante": "Nacional",
        "visitante": "Deportivo La Guaira",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-1f-03-ida",
        "fase": "1ª Fase",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "data_hora": "2027-02-03T21:00:00-03:00",
        "data_texto": "03/02/2027 - 21:00",
        "estadio": "Estádio Defensores del Chaco, Assunção - Paraguai",
        "mandante": "Deportivo Recoleta",
        "visitante": "Universidad Católica",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-1f-03-volta",
        "fase": "1ª Fase",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "data_hora": "2027-02-10T19:00:00-03:00",
        "data_texto": "10/02/2027 - 19:00",
        "estadio": "Estádio Olímpico Atahualpa, Quito - Equador",
        "mandante": "Universidad Católica",
        "visitante": "Deportivo Recoleta",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-01",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "data_hora": "2027-02-17T21:30:00-03:00",
        "data_texto": "17/02/2027 - 21:30",
        "estadio": "Vila Belmiro, Santos - SP",
        "mandante": "Santos",
        "visitante": "Everton",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-02",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "data_hora": "2027-02-24T21:30:00-03:00",
        "data_texto": "24/02/2027 - 21:30",
        "estadio": "Sausalito, Viña del Mar - Chile",
        "mandante": "Everton",
        "visitante": "Santos",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-03-ida",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "data_hora": "2027-02-17T21:30:00-03:00",
        "data_texto": "17/02/2027 - 21:30",
        "estadio": "Estádio Francisco Sánchez Rumoroso, Coquimbo - Chile",
        "mandante": "Coquimbo Unido",
        "visitante": "América de Cali",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-03-volta",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "data_hora": "2027-02-24T19:30:00-03:00",
        "data_texto": "24/02/2027 - 19:30",
        "estadio": "Estádio Olímpico Pascual Guerrero, Cáli - Colômbia",
        "mandante": "América de Cali",
        "visitante": "Coquimbo Unido",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-04-ida",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "data_hora": "2027-02-18T19:00:00-03:00",
        "data_texto": "18/02/2027 - 19:00",
        "estadio": "Estádio Gonzalo Pozo, Quito - Equador",
        "mandante": "Aucas",
        "visitante": "Montevideo City Torque",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-04-volta",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "data_hora": "2027-02-25T21:00:00-03:00",
        "data_texto": "25/02/2027 - 21:00",
        "estadio": "Estádio Centenario, Montevidéu - Uruguai",
        "mandante": "Montevideo City Torque",
        "visitante": "Aucas",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-05-ida",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "data_hora": "2027-02-16T21:30:00-03:00",
        "data_texto": "16/02/2027 - 21:30",
        "estadio": "Estádio Bautista Gargantini, Mendoza - Argentina",
        "mandante": "Independiente Rivadavia",
        "visitante": "The Strongest",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-05-volta",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "data_hora": "2027-02-23T20:30:00-03:00",
        "data_texto": "23/02/2027 - 20:30",
        "estadio": "La Paz - Bolívia",
        "mandante": "The Strongest",
        "visitante": "Independiente Rivadavia",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-06-ida",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "data_hora": "2027-02-18T19:00:00-03:00",
        "data_texto": "18/02/2027 - 19:00",
        "estadio": "Estádio IPD de Huancayo, Huancayo - Peru",
        "mandante": "Sport Huancayo",
        "visitante": "Atlético Nacional",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
    {
        "id": "pre-lib-2027-2f-06-volta",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "data_hora": "2027-02-25T19:00:00-03:00",
        "data_texto": "25/02/2027 - 19:00",
        "estadio": "Estádio Atanasio Girardot, Medellín - Colômbia",
        "mandante": "Atlético Nacional",
        "visitante": "Sport Huancayo",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "status": "agendado",
        "encerrado": False,
        "gols": [],
        "cartoes_amarelos": [],
        "cartoes_vermelhos": [],
        "penaltis": None,
    },
]


def _extrair_eventos_espn(competition: Dict[str, Any], competitors: List[Dict[str, Any]]) -> Dict[str, Any]:
    mapa_times = {
        str((c.get("team") or {}).get("id") or ""): (
            (c.get("team") or {}).get("displayName") or (c.get("team") or {}).get("name") or ""
        )
        for c in competitors
    }
    gols: List[Dict[str, Any]] = []
    amarelos: List[Dict[str, Any]] = []
    vermelhos: List[Dict[str, Any]] = []

    for detail in competition.get("details") or []:
        tipo_txt = str(((detail.get("type") or {}).get("text")) or detail.get("text") or "").lower()
        minuto = ((detail.get("clock") or {}).get("displayValue") or "").strip() or None
        time_nome = mapa_times.get(str(((detail.get("team") or {}).get("id")) or ""), "")
        atletas = detail.get("athletesInvolved") or []
        jogador = ((atletas[0] or {}).get("displayName") or "").strip() or None

        if detail.get("scoringPlay") or "goal" in tipo_txt or "gol" in tipo_txt:
            periodo = "Pênaltis" if "penalt" in tipo_txt or "shootout" in tipo_txt else "Tempo regulamentar"
            gols.append({"jogador": jogador, "minuto": minuto, "periodo": periodo, "time": time_nome})
        elif detail.get("redCard") or "red card" in tipo_txt or "vermelho" in tipo_txt:
            vermelhos.append({"jogador": jogador, "minuto": minuto, "time": time_nome})
        elif detail.get("yellowCard") or "yellow card" in tipo_txt or "amarelo" in tipo_txt:
            amarelos.append({"jogador": jogador, "minuto": minuto, "time": time_nome})

    return {"gols": gols, "cartoes_amarelos": amarelos, "cartoes_vermelhos": vermelhos}


def _mesclar_recopa_espn(base_jogos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    jogos = [json.loads(json.dumps(j)) for j in base_jogos]
    try:
        req = urllib.request.Request(
            ESPN_RECOPA_URL,
            headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            payload = json.loads(resp.read().decode("utf-8")) if resp.status == 200 else {}
    except Exception:
        return jogos

    eventos = payload.get("events") or []
    for jogo in jogos:
        dt_base = _parse_inicio_br(jogo)
        dia_base = dt_base.strftime("%Y-%m-%d") if dt_base else ""
        for ev in eventos:
            dt_ev = _parse_inicio_br({"data_hora": ev.get("date")})
            if not dt_ev or dt_ev.strftime("%Y-%m-%d") != dia_base:
                continue

            status_type = ((ev.get("status") or {}).get("type") or {})
            state = str(status_type.get("state") or "pre").lower()
            name_type = str(status_type.get("name") or "").upper()
            detail = " ".join(str(status_type.get(k) or "").lower() for k in ("description", "detail", "shortDetail"))
            completed = bool(status_type.get("completed", False))
            clock = (ev.get("status") or {}).get("displayClock") or status_type.get("shortDetail")

            comp = (ev.get("competitions") or [{}])[0]
            competitors = comp.get("competitors") or []
            home_c = next((c for c in competitors if c.get("homeAway") == "home"), {})
            away_c = next((c for c in competitors if c.get("homeAway") == "away"), {})

            if completed or state == "post":
                jogo["encerrado"] = True
                jogo["status_fonte"] = "encerrado"
            elif "PENALT" in name_type or "shootout" in detail:
                jogo["status_fonte"] = "penaltis"
            elif name_type == "STATUS_HALFTIME" or "halftime" in detail:
                jogo["status_fonte"] = "intervalo"
            elif "extra" in detail or "aet" in detail:
                jogo["status_fonte"] = "prorrogacao"
            elif state == "in":
                jogo["status_fonte"] = "ao_vivo"

            jogo["tempo_jogo"] = clock
            if home_c.get("score") is not None:
                jogo["placar_mandante"] = int(str(home_c.get("score")).split()[0])
            if away_c.get("score") is not None:
                jogo["placar_visitante"] = int(str(away_c.get("score")).split()[0])

            if home_c.get("shootoutScore") is not None or away_c.get("shootoutScore") is not None:
                jogo["penaltis"] = {
                    "home": int(home_c.get("shootoutScore") or 0),
                    "away": int(away_c.get("shootoutScore") or 0),
                    "ativo": not jogo["encerrado"],
                }

            eventos_extraidos = _extrair_eventos_espn(comp, competitors)
            jogo["gols"] = eventos_extraidos["gols"]
            jogo["cartoes_amarelos"] = eventos_extraidos["cartoes_amarelos"]
            jogo["cartoes_vermelhos"] = eventos_extraidos["cartoes_vermelhos"]
            break

    return jogos


class SportsService:
    _cache_jogos: Dict[str, List[Dict[str, Any]]] = {}
    _polling_task: Optional[asyncio.Task] = None

    @classmethod
    async def buscar_fonte_externa(cls, sport: str) -> List[Dict[str, Any]]:
        slug = sport.strip().lower()
        if slug == "libertadores":
            return [dict(item) for item in JOGOS_BASE_LIBERTADORES_2027]
        if slug in {"recopa", "recopa-sul-americana", "recopa-2027"}:
            return await asyncio.to_thread(_mesclar_recopa_espn, JOGOS_RECOPA_2027)
        return []

    @classmethod
    async def sincronizar_competicao(cls, sport: str) -> List[Dict[str, Any]]:
        slug = sport.strip().lower()
        brutos = await cls.buscar_fonte_externa(slug)
        agora_br = datetime.now(TZ_BR)
        processados = [enriquecer_jogo(item, agora_br=agora_br) for item in brutos]
        cls._cache_jogos[slug] = processados
        return processados

    @classmethod
    def _obter_jogos_sincronos(cls, sport: str) -> List[Dict[str, Any]]:
        slug = sport.strip().lower()
        agora_br = datetime.now(TZ_BR)
        if slug in cls._cache_jogos:
            return [enriquecer_jogo(item, agora_br=agora_br) for item in cls._cache_jogos[slug]]
        if slug == "libertadores":
            processados = [enriquecer_jogo(item, agora_br=agora_br) for item in JOGOS_BASE_LIBERTADORES_2027]
            cls._cache_jogos[slug] = processados
            return processados
        if slug in {"recopa", "recopa-sul-americana", "recopa-2027"}:
            brutos = _mesclar_recopa_espn(JOGOS_RECOPA_2027)
            processados = [enriquecer_jogo(item, agora_br=agora_br) for item in brutos]
            cls._cache_jogos[slug] = processados
            return processados
        return []

    @classmethod
    def listar_jogos(cls, sport: str, aba: Optional[str] = None) -> Dict[str, Any]:
        slug = sport.strip().lower()
        jogos = cls._obter_jogos_sincronos(slug)
        if aba:
            aba_alvo = aba.strip().lower()
            jogos = [j for j in jogos if str(j.get("aba", "")).lower() == aba_alvo]

        nomes = {
            "libertadores": "Pré-Libertadores",
            "recopa": "Recopa Sul-Americana",
            "recopa-sul-americana": "Recopa Sul-Americana",
            "recopa-2027": "Recopa Sul-Americana",
        }

        return {
            "campeonato": nomes.get(slug, slug),
            "temporada": 2027,
            "polling_segundos": 30,
            "atualizado_em": datetime.now(timezone.utc).isoformat(),
            "clubes": dict(ESCUDOS_CLUBES),
            "jogos": jogos,
        }

    @classmethod
    def obter_libertadores(cls, aba: Optional[str] = None) -> Dict[str, Any]:
        return cls.listar_jogos(sport="libertadores", aba=aba)

    @classmethod
    def obter_recopa_2027(cls, aba: Optional[str] = None) -> Dict[str, Any]:
        return cls.listar_jogos(sport="recopa", aba=aba)

    @classmethod
    def fetch_sport_data(cls, sport_name: str) -> List[Dict[str, Any]]:
        return cls._obter_jogos_sincronos(sport_name)

    @classmethod
    async def iniciar_polling_background(
        cls,
        competicoes: Optional[List[str]] = None,
        intervalo_segundos: int = 30,
    ) -> None:
        if cls._polling_task and not cls._polling_task.done():
            return

        alvos = competicoes or [
            "libertadores",
            "recopa",
            "mundial-de-clubes",
            "copa-sul-americana",
            "copa-do-brasil",
        ]

        async def _loop() -> None:
            while True:
                for comp in alvos:
                    try:
                        await cls.sincronizar_competicao(comp)
                    except Exception:
                        pass
                await asyncio.sleep(intervalo_segundos)

        cls._polling_task = asyncio.create_task(_loop())
