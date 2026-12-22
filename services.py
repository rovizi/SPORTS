# -*- coding: utf-8 -*-

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import quote
import unicodedata

import requests

SPORTS_ENDPOINTS: Dict[str, str] = {
    "mundial-de-clubes": "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.cwc/scoreboard",
    "libertadores": "https://site.api.espn.com/apis/site/v2/sports/soccer/conmebol.libertadores/scoreboard",
    "copa-sul-americana": "https://site.api.espn.com/apis/site/v2/sports/soccer/conmebol.sudamericana/scoreboard",
    "copa-do-brasil": "https://site.api.espn.com/apis/site/v2/sports/soccer/bra.copa_do_brasil/scoreboard",
}

ESCUDO_PADRAO_PRE_LIBERTADORES: str = "https://i.postimg.cc/0y8f9x3k/escudo-generico.png"

ESCUDOS_PRE_LIBERTADORES_2027: Dict[str, str] = {
    "santos": "https://i.postimg.cc/7Y1q8n2p/santos-2027.png",
    "everton": "https://i.postimg.cc/28K9m4xL/everton-chile-2027.png",
    "everton de vina del mar": "https://i.postimg.cc/28K9m4xL/everton-chile-2027.png",
    "botafogo": "https://i.postimg.cc/63L5p9wR/botafogo-2027.png",
    "bahia": "https://i.postimg.cc/4d8R2v7T/bahia-2027.png",
    "bragantino": "https://i.postimg.cc/8z3N7k1M/bragantino-2027.png",
    "red bull bragantino": "https://i.postimg.cc/8z3N7k1M/bragantino-2027.png",
    "cerro porteno": "https://i.postimg.cc/1t5V9c6B/cerro-porteno-2027.png",
    "nacional": "https://i.postimg.cc/9p2W4x8J/nacional-2027.png",
    "penarol": "https://i.postimg.cc/5m7Y3h2G/penarol-2027.png",
    "colocolo": "https://i.postimg.cc/3k6B8n4D/colo-colo-2027.png",
    "colo colo": "https://i.postimg.cc/3k6B8n4D/colo-colo-2027.png",
    "universidad de chile": "https://i.postimg.cc/0j9M2p5F/u-de-chile-2027.png",
    "alianza lima": "https://i.postimg.cc/7h4L1q9S/alianza-lima-2027.png",
    "sporting cristal": "https://i.postimg.cc/2g8X5v3K/sporting-cristal-2027.png",
    "melgar": "https://i.postimg.cc/6f1C7b8A/melgar-2027.png",
    "independiente del valle": "https://i.postimg.cc/4n9Z2j6E/idv-2027.png",
    "barcelona sc": "https://i.postimg.cc/8b3Q6m1H/barcelona-sc-2027.png",
    "barcelona": "https://i.postimg.cc/8b3Q6m1H/barcelona-sc-2027.png",
    "ldu": "https://i.postimg.cc/1v5T8r4N/ldu-2027.png",
    "liga de quito": "https://i.postimg.cc/1v5T8r4N/ldu-2027.png",
    "millonarios": "https://i.postimg.cc/9x2D4w7P/millonarios-2027.png",
    "atletico nacional": "https://i.postimg.cc/5r7F9y2Q/atletico-nacional-2027.png",
    "the strongest": "https://i.postimg.cc/3w6H1u8Z/the-strongest-2027.png",
    "bolivar": "https://i.postimg.cc/0m9J3k5Y/bolivar-2027.png",
}

CONFRONTOS_SEGUNDA_FASE_2027: List[Dict[str, Any]] = [
    {
        "id": "pre-lib-2027-2f-01",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Ida",
        "data_hora": "2027-02-17T21:30:00-03:00",
        "data_texto": "17/02/2027 - 21:30",
        "status": "agendado",
        "mandante": "Santos",
        "visitante": "Everton",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "local": "Vila Belmiro, Santos - SP",
    },
    {
        "id": "pre-lib-2027-2f-02",
        "fase": "2ª Fase",
        "status_fase": "confirmada",
        "rodada": "Volta",
        "data_hora": "2027-02-24T21:30:00-03:00",
        "data_texto": "24/02/2027 - 21:30",
        "status": "agendado",
        "mandante": "Everton",
        "visitante": "Santos",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "vs",
        "local": "Sausalito, Viña del Mar - Chile",
    },
]

FASES_PRE_LIBERTADORES_2027: List[Dict[str, Any]] = [
    {
        "fase": "1ª Fase",
        "status": "pendente",
        "descricao": "Confrontos e datas pendentes de definição oficial.",
        "jogos": [],
    },
    {
        "fase": "2ª Fase",
        "status": "confirmada",
        "descricao": "Confrontos confirmados para a temporada 2027.",
        "jogos": CONFRONTOS_SEGUNDA_FASE_2027,
    },
    {
        "fase": "3ª Fase",
        "status": "pendente",
        "descricao": "Confrontos e datas pendentes de definição oficial.",
        "jogos": [],
    },
]

HISTORICO_MUNDIAL_2026: List[Dict[str, Any]] = [
    {
        "id": "mundial-2026-final",
        "temporada": 2026,
        "fase": "Final",
        "status": "encerrado",
        "data_texto": "Encerrado (Temporada 2026)",
        "mandante": "Campeão Europeu",
        "visitante": "Campeão Sul-Americano",
        "placar_mandante": None,
        "placar_visitante": None,
        "placar": "Encerrado",
        "local": "Mundial de Clubes 2026",
    }
]


def _normalizar_texto(texto: Optional[str]) -> str:
    if not texto:
        return ""
    sem_acentos = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return " ".join(sem_acentos.lower().strip().split())


def _resolver_escudo(time_nome: Optional[str], logo_espn: Optional[str] = None) -> str:
    chave = _normalizar_texto(time_nome)
    if chave in ESCUDOS_PRE_LIBERTADORES_2027:
        return ESCUDOS_PRE_LIBERTADORES_2027[chave]
    for nome_mapeado, url in ESCUDOS_PRE_LIBERTADORES_2027.items():
        if chave and (nome_mapeado in chave or chave in nome_mapeado):
            return url
    if logo_espn:
        return logo_espn
    if chave:
        return f"https://ui-avatars.com/api/?name={quote(time_nome or 'Time')}&background=0f172a&color=ffffff&size=128"
    return ESCUDO_PADRAO_PRE_LIBERTADORES


def _enriquecer_jogo(jogo: Dict[str, Any], temporada: int, competicao: str) -> Dict[str, Any]:
    mandante = jogo.get("mandante") or jogo.get("home_team") or "A definir"
    visitante = jogo.get("visitante") or jogo.get("away_team") or "A definir"
    escudo_mandante = jogo.get("escudo_mandante") or jogo.get("home_logo") or _resolver_escudo(mandante)
    escudo_visitante = jogo.get("escudo_visitante") or jogo.get("away_logo") or _resolver_escudo(visitante)
    placar = jogo.get("placar") or jogo.get("score") or "vs"
    local = jogo.get("local") or jogo.get("venue") or ""
    data_texto = jogo.get("data_texto") or jogo.get("date") or ""
    status = jogo.get("status") or "agendado"

    return {
        **jogo,
        "temporada": jogo.get("temporada", temporada),
        "competicao": jogo.get("competicao", competicao),
        "mandante": mandante,
        "visitante": visitante,
        "home_team": mandante,
        "away_team": visitante,
        "escudo_mandante": escudo_mandante,
        "escudo_visitante": escudo_visitante,
        "home_logo": escudo_mandante,
        "away_logo": escudo_visitante,
        "placar": placar,
        "score": placar,
        "local": local,
        "venue": local,
        "data_texto": data_texto,
        "date": data_texto,
        "status": status,
    }


def _montar_payload_pre_libertadores_2027(agora: Optional[datetime] = None) -> Dict[str, Any]:
    referencia = agora or datetime.now(timezone.utc)
    jogos_confirmados = [
        _enriquecer_jogo(jogo, temporada=2027, competicao="Pré-Libertadores")
        for jogo in CONFRONTOS_SEGUNDA_FASE_2027
    ]

    return {
        "campeonato": "Pré-Libertadores",
        "competicao_slug": "libertadores",
        "temporada": 2027,
        "ciclo_anterior_encerrado": "Mundial de Clubes 2026",
        "atualizado_em": referencia.isoformat(),
        "intervalo_polling_segundos": 10,
        "fases_status": {
            "1a_fase": "pendente",
            "2a_fase": "confirmada",
            "3a_fase": "pendente",
        },
        "fases": FASES_PRE_LIBERTADORES_2027,
        "clubes": ESCUDOS_PRE_LIBERTADORES_2027,
        "jogos": jogos_confirmados,
        "total_jogos": len(jogos_confirmados),
    }


def obter_payload_mundial(forcar_atualizacao: bool = False) -> Dict[str, Any]:
    _ = forcar_atualizacao
    jogos_historico = [
        _enriquecer_jogo(jogo, temporada=2026, competicao="Mundial de Clubes")
        for jogo in HISTORICO_MUNDIAL_2026
    ]
    return {
        "campeonato": "Mundial de Clubes",
        "competicao_slug": "mundial-de-clubes",
        "temporada": 2026,
        "status_edicao": "encerrado",
        "atualizado_em": datetime.now(timezone.utc).isoformat(),
        "intervalo_polling_segundos": 10,
        "jogos": jogos_historico,
        "total_jogos": len(jogos_historico),
    }


def _consultar_espn_scoreboard(sport: str) -> List[Dict[str, Any]]:
    url = SPORTS_ENDPOINTS.get(sport)
    if not url:
        return []
    try:
        resp = requests.get(url, timeout=8)
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    eventos = data.get("events") or []
    jogos_formatados: List[Dict[str, Any]] = []

    for evento in eventos:
        competicoes = evento.get("competitions") or []
        comp = competicoes[0] if competicoes else {}
        competidores = comp.get("competitors") or []

        mandante_obj = next((c for c in competidores if c.get("homeAway") == "home"), {})
        visitante_obj = next((c for c in competidores if c.get("homeAway") == "away"), {})

        mandante = (mandante_obj.get("team") or {}).get("displayName") or "A definir"
        visitante = (visitante_obj.get("team") or {}).get("displayName") or "A definir"
        logo_home = (mandante_obj.get("team") or {}).get("logo")
        logo_away = (visitante_obj.get("team") or {}).get("logo")

        placar_home = mandante_obj.get("score")
        placar_away = visitante_obj.get("score")
        status_desc = ((comp.get("status") or {}).get("type") or {}).get("state") or "pre"

        if status_desc in ("in", "post") and placar_home is not None and placar_away is not None:
            placar = f"{placar_home} x {placar_away}"
        else:
            placar = "vs"

        local = ((comp.get("venue") or {}).get("fullName")) or ""
        data_texto = evento.get("date") or ""

        jogos_formatados.append(
            _enriquecer_jogo(
                {
                    "id": str(evento.get("id") or f"{sport}-{len(jogos_formatados) + 1}"),
                    "fase": ((comp.get("notes") or [{}])[0].get("headline")) or "Temporada 2027",
                    "status": status_desc,
                    "data_texto": data_texto,
                    "mandante": mandante,
                    "visitante": visitante,
                    "placar_mandante": placar_home,
                    "placar_visitante": placar_away,
                    "placar": placar,
                    "local": local,
                },
                temporada=2027,
                competicao=sport,
            )
        )

    return jogos_formatados


def listar_pre_libertadores_2027(agora: Optional[datetime] = None) -> List[Dict[str, Any]]:
    payload = _montar_payload_pre_libertadores_2027(agora=agora)
    return payload.get("jogos", [])


def listar_jogos(sport: Optional[str] = None, aba: Optional[str] = None) -> Dict[str, Any]:
    slug = _normalizar_texto(sport).replace(" ", "-") if sport else "libertadores"
    aba_norm = _normalizar_texto(aba)

    if slug in ("mundial-de-clubes", "mundial", "fifa-cwc") or aba_norm in ("mundial", "mundial-de-clubes"):
        return obter_payload_mundial()

    if slug in ("libertadores", "pre-libertadores", "conmebol-libertadores"):
        return _montar_payload_pre_libertadores_2027()

    jogos = _consultar_espn_scoreboard(slug)
    return {
        "campeonato": slug.replace("-", " ").title(),
        "competicao_slug": slug,
        "temporada": 2027,
        "atualizado_em": datetime.now(timezone.utc).isoformat(),
        "intervalo_polling_segundos": 10,
        "jogos": jogos,
        "total_jogos": len(jogos),
    }


def obter_jogo(jogo_id: str, sport: Optional[str] = None) -> Optional[Dict[str, Any]]:
    payload = listar_jogos(sport=sport)
    for jogo in payload.get("jogos", []):
        if str(jogo.get("id")) == str(jogo_id):
            return jogo
    return None


class SportsService:
    def __init__(self, endpoints: Optional[Dict[str, str]] = None) -> None:
        self.endpoints = endpoints if endpoints is not None else SPORTS_ENDPOINTS

    @classmethod
    def fetch_sport_data(cls, sport_name: str) -> List[Dict[str, Any]]:
        payload = listar_jogos(sport=sport_name)
        jogos = payload.get("jogos") or []
        normalizados: List[Dict[str, Any]] = []
        for jogo in jogos:
            if not isinstance(jogo, dict):
                continue
            item = dict(jogo)
            item.setdefault("score", item.get("placar"))
            item.setdefault("venue", item.get("local") or "")
            normalizados.append(item)
        return normalizados

    @classmethod
    def obter_libertadores(cls, aba: Optional[str] = None) -> Dict[str, Any]:
        payload = listar_jogos(sport="libertadores", aba=aba)
        return {
            "campeonato": payload.get("campeonato", "Pré-Libertadores"),
            "competicao_slug": "libertadores",
            "temporada": payload.get("temporada", 2027),
            "ciclo_anterior_encerrado": payload.get("ciclo_anterior_encerrado", "Mundial de Clubes 2026"),
            "atualizado_em": payload.get("atualizado_em"),
            "intervalo_polling_segundos": payload.get("intervalo_polling_segundos", 10),
            "fases_status": payload.get(
                "fases_status",
                {"1a_fase": "pendente", "2a_fase": "confirmada", "3a_fase": "pendente"},
            ),
            "fases": payload.get("fases", FASES_PRE_LIBERTADORES_2027),
            "clubes": payload.get("clubes", ESCUDOS_PRE_LIBERTADORES_2027),
            "jogos": payload.get("jogos", []),
            "total_jogos": payload.get("total_jogos", len(payload.get("jogos", []))),
        }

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
