from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

TZ_BRT = ZoneInfo("America/Sao_Paulo")

ESCUDOS_CLUBES: Dict[str, str] = {
    "flamengo": "https://i.postimg.cc/263CwVP2/flamengo-logo-0.png",
    "cr flamengo": "https://i.postimg.cc/263CwVP2/flamengo-logo-0.png",
    "clube de regatas do flamengo": "https://i.postimg.cc/263CwVP2/flamengo-logo-0.png",
    "palmeiras": "https://i.postimg.cc/9QJMY5r8/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "sociedade esportiva palmeiras": "https://i.postimg.cc/9QJMY5r8/593-5932129-se-palmeiras-hd-logo-png-escudo-png-palmeiras-(1).png",
    "boca juniors": "https://ssl.gstatic.com/onebox/media/sports/logos/optimized/t9-0G0M0y3x6k1l6l7h_500x500.png",
    "ca boca juniors": "https://ssl.gstatic.com/onebox/media/sports/logos/optimized/t9-0G0M0y3x6k1l6l7h_500x500.png",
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


def _normalizar_clube(nome: Optional[str]) -> str:
    return (nome or "").strip().lower()


def _obter_escudo(nome: Optional[str]) -> Optional[str]:
    return ESCUDOS_CLUBES.get(_normalizar_clube(nome))


def _parse_iso_brt(valor: Optional[str]) -> Optional[datetime]:
    if not valor:
        return None
    dt = datetime.fromisoformat(valor)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=TZ_BRT)
    return dt.astimezone(TZ_BRT)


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

    return {
        "jogador": jogador,
        "autor": jogador,
        "time": time_raw,
        "lado": lado,
        "minuto": gol.get("minuto") or gol.get("minute"),
        "periodo": gol.get("periodo") or gol.get("half") or "tempo_normal",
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
        return {
            "mandante": mandante,
            "visitante": visitante,
            "score_text": score_text,
            "placar_penaltis": score_text,
            "vencedor": penaltis.get("vencedor"),
            "cobrancas": penaltis.get("cobrancas") or [],
        }
    return {"score_text": str(penaltis), "placar_penaltis": str(penaltis)}


class SportsService:
    POLLING_SEGUNDOS = 30
    _cache_jogos: Dict[str, List[Dict[str, Any]]] = {}
    _polling_task: Optional[asyncio.Task] = None

    @classmethod
    def _normalizar_slug(cls, sport: str) -> str:
        chave = (sport or "").strip().lower()
        return ALIAS_COMPETICOES.get(chave, chave)

    @classmethod
    def buscar_fonte_externa(cls, sport: str) -> List[Dict[str, Any]]:
        slug = cls._normalizar_slug(sport)
        if slug == "supercopa":
            return [dict(item) for item in JOGOS_SUPERCOPA_2027]
        if slug == "recopa":
            return [dict(item) for item in JOGOS_RECOPA_2027]
        return []

    @classmethod
    def _obter_jogos_sincronos(cls, slug: str) -> List[Dict[str, Any]]:
        if slug in cls._cache_jogos:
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
        escudo_mandante = item.get("escudo_mandante") or _obter_escudo(mandante)
        escudo_visitante = item.get("escudo_visitante") or _obter_escudo(visitante)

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

        penaltis = _normalizar_penaltis(item.get("penaltis"))
        permite_prorrogacao = bool(item.get("permite_prorrogacao", True))
        permite_penaltis = bool(item.get("permite_penaltis", True))

        status_raw = (item.get("status") or "agendado").strip().lower()
        inicio = _parse_iso_brt(item.get("data_hora"))

        teve_prorrogacao = bool(
            item.get("teve_prorrogacao")
            or status_raw in {"prorrogacao", "extra_time", "encerrado_prorrogacao"}
            or any((g.get("periodo") == "prorrogacao") for g in gols)
        )
        foi_para_penaltis = bool(
            item.get("foi_para_penaltis")
            or penaltis is not None
            or status_raw in {"penaltis", "penalties", "encerrado_penaltis"}
        )

        em_prorrogacao = False
        em_penaltis = False

        if item.get("encerrado") or status_raw in {
            "encerrado",
            "finalizado",
            "ft",
            "encerrado_prorrogacao",
            "encerrado_penaltis",
        }:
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
        elif status_raw in {"penaltis", "penalties"}:
            status_final = "ao_vivo"
            em_penaltis = True
            tempo_jogo = item.get("tempo_jogo") or "Disputa de pênaltis"
            cor_hex = "#EAB308"
        elif status_raw in {"prorrogacao", "extra_time"}:
            status_final = "ao_vivo"
            em_prorrogacao = True
            tempo_jogo = item.get("tempo_jogo") or "Prorrogação"
            cor_hex = "#16A34A"
        elif status_raw in {"acrescimos", "stoppage"}:
            status_final = "ao_vivo"
            tempo_jogo = item.get("tempo_jogo") or "Nos acréscimos"
            cor_hex = "#16A34A"
        elif status_raw in {"ao_vivo", "live", "em_andamento"} or (
            inicio is not None and now >= (inicio - timedelta(minutes=10))
        ):
            status_final = "ao_vivo"
            tempo_jogo = item.get("tempo_jogo") or "Em andamento"
            cor_hex = "#16A34A"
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

        item.update(
            {
                "status": status_final,
                "encerrado": status_final == "encerrado",
                "tempo_jogo": tempo_jogo,
                "cor_hex": cor_hex,
                "polling_segundos": cls.POLLING_SEGUNDOS,
                "placar": placar_texto,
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
