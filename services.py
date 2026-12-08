
# -*- coding: utf-8 -*-

"""
services.py - API Esportes
Foco atual: Mundial de Clubes (Palmeiras vs Toluca - 09/12/2026 às 14:00 BRT, Estádio Jassim Bin Hamad - Doha, Catar).
Regras de status e cor:
- Em andamento -> verde
- Intervalo -> amarelo
- Encerrado / Partida finalizada -> gelo (aba encerrados, mantendo os dois escudos e os times)
Engatilhados para 2027: Copa do Brasil, Libertadores e Copa Sul-Americana.
"""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo
import requests
from config import SPORTS_ENDPOINTS

TZ_SAO_PAULO = ZoneInfo("America/Sao_Paulo")
ANTECEDENCIA_AO_VIVO = timedelta(minutes=10)

# Horário da partida: 09/12/2026 às 14:00 BRT
INICIO_PALMEIRAS_TOLUCA = "2026-12-09T14:00:00-03:00"

# Janelas estimadas a partir do início (14:00)
DURACAO_PRIMEIRO_TEMPO = timedelta(minutes=45)
DURACAO_INTERVALO = timedelta(minutes=15)
DURACAO_SEGUNDO_TEMPO = timedelta(minutes=45)
ACRESCIMOS_E_POS_JOGO = timedelta(minutes=25)

# Controles manuais opcionais
INTERVALO_MANUAL: bool = False
ENCERRADO_MANUAL: bool = False

# Placar atual configurável
PLACAR_ATUAL: str = "0 x 0"

ESCUDOS_CLUBES: Dict[str, str] = {
    "Palmeiras": "https://postimg.cc/64CsgfyW",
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

# Engatilhados para ativar nos menus em 2027 após o jogo do Mundial
COMPETICOES_2027_ENGATILHADAS: Dict[str, Dict[str, Any]] = {
    "copa-do-brasil": {
        "nome": "Copa do Brasil",
        "temporada": 2027,
        "ativo": False,
        "jogos": [],
    },
    "libertadores": {
        "nome": "Libertadores",
        "temporada": 2027,
        "ativo": False,
        "jogos": [],
    },
    "copa-sul-americana": {
        "nome": "Copa Sul-Americana",
        "temporada": 2027,
        "ativo": False,
        "jogos": [],
    },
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


def _resolver_dia_relativo(inicio_dt: datetime, agora: datetime) -> Dict[str, str]:
    data_jogo = inicio_dt.date()
    data_hoje = agora.date()
    diferenca_dias = (data_jogo - data_hoje).days

    if diferenca_dias == 0:
        return {
            "dia_relativo": "hoje",
            "rotulo_dia": "Hoje",
            "texto_chamada": f"Hoje às {inicio_dt.strftime('%H:%M')}",
        }
    if diferenca_dias == 1:
        return {
            "dia_relativo": "amanha",
            "rotulo_dia": "Amanhã",
            "texto_chamada": f"Amanhã às {inicio_dt.strftime('%H:%M')}",
        }
    if diferenca_dias == -1:
        return {
            "dia_relativo": "ontem",
            "rotulo_dia": "Ontem",
            "texto_chamada": f"Ontem às {inicio_dt.strftime('%H:%M')}",
        }

    data_formatada = inicio_dt.strftime("%d/%m/%Y")
    return {
        "dia_relativo": "outra_data",
        "rotulo_dia": data_formatada,
        "texto_chamada": f"{data_formatada} às {inicio_dt.strftime('%H:%M')}",
    }


def _estado_encerrado_gelo(placar_atual: Optional[str] = "0 x 0") -> Dict[str, Any]:
    placar = placar_atual or "0 x 0"
    return {
        "aba": "encerrados",
        "status": "Encerrado",
        "estado_partida": "Partida finalizada",
        "descricao_status": "Encerrado • Partida finalizada",
        "exibicao_centro": placar,
        "placar": placar,
        "ao_vivo": False,
        "encerrado": True,
        **CORES_STATUS["gelo"],
    }


def _resolver_estado_partida(
    inicio_iso: Optional[str],
    placar_atual: Optional[str] = "0 x 0",
    forcar_intervalo: bool = False,
    forcar_encerrado: bool = False,
) -> Dict[str, Any]:
    if forcar_encerrado:
        return _estado_encerrado_gelo(placar_atual)

    if not inicio_iso:
        return {
            "aba": "agendados",
            "status": "Agendado",
            "estado_partida": "Agendado",
            "descricao_status": "Agendado",
            "exibicao_centro": "vs",
            "placar": None,
            "ao_vivo": False,
            "encerrado": False,
            **CORES_STATUS["neutro"],
        }

    agora = datetime.now(TZ_SAO_PAULO)
    inicio = datetime.fromisoformat(inicio_iso)
    if inicio.tzinfo is None:
        inicio = inicio.replace(tzinfo=TZ_SAO_PAULO)
    else:
        inicio = inicio.astimezone(TZ_SAO_PAULO)

    janela_abertura = inicio - ANTECEDENCIA_AO_VIVO
    fim_primeiro_tempo = inicio + DURACAO_PRIMEIRO_TEMPO
    fim_intervalo = fim_primeiro_tempo + DURACAO_INTERVALO
    fim_jogo = fim_intervalo + DURACAO_SEGUNDO_TEMPO + ACRESCIMOS_E_POS_JOGO

    if forcar_intervalo:
        return {
            "aba": "ao_vivo",
            "status": "Intervalo",
            "estado_partida": "Intervalo",
            "descricao_status": "Intervalo",
            "exibicao_centro": placar_atual or "0 x 0",
            "placar": placar_atual or "0 x 0",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["amarelo"],
        }

    if agora < janela_abertura:
        return {
            "aba": "agendados",
            "status": "Agendado",
            "estado_partida": "Agendado",
            "descricao_status": "Agendado",
            "exibicao_centro": "vs",
            "placar": None,
            "ao_vivo": False,
            "encerrado": False,
            **CORES_STATUS["neutro"],
        }

    if janela_abertura <= agora < inicio:
        return {
            "aba": "ao_vivo",
            "status": "Ao vivo (Aguardando início)",
            "estado_partida": "Em andamento",
            "descricao_status": "Ao vivo (Aguardando início)",
            "exibicao_centro": placar_atual or "0 x 0",
            "placar": placar_atual or "0 x 0",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    if inicio <= agora < fim_primeiro_tempo:
        return {
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "Em andamento",
            "descricao_status": "Em andamento",
            "exibicao_centro": placar_atual or "0 x 0",
            "placar": placar_atual or "0 x 0",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    if fim_primeiro_tempo <= agora < fim_intervalo:
        return {
            "aba": "ao_vivo",
            "status": "Intervalo",
            "estado_partida": "Intervalo",
            "descricao_status": "Intervalo",
            "exibicao_centro": placar_atual or "0 x 0",
            "placar": placar_atual or "0 x 0",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["amarelo"],
        }

    if fim_intervalo <= agora <= fim_jogo:
        return {
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "Em andamento",
            "descricao_status": "Em andamento",
            "exibicao_centro": placar_atual or "0 x 0",
            "placar": placar_atual or "0 x 0",
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    return _estado_encerrado_gelo(placar_atual)


def _jogos_mundial_de_clubes() -> List[Dict[str, Any]]:
    home_team = "Palmeiras"
    away_team = "Toluca"
    local_partida = "Estádio Jassim Bin Hamad (Doha, Catar)"
    agora = datetime.now(TZ_SAO_PAULO)
    inicio_dt = datetime.fromisoformat(INICIO_PALMEIRAS_TOLUCA).astimezone(TZ_SAO_PAULO)
    estado = _resolver_estado_partida(
        INICIO_PALMEIRAS_TOLUCA,
        placar_atual=PLACAR_ATUAL,
        forcar_intervalo=INTERVALO_MANUAL,
        forcar_encerrado=ENCERRADO_MANUAL,
    )
    info_dia = _resolver_dia_relativo(inicio_dt, agora)

    return [
        {
            "id": "mundial-palmeiras-toluca-2026-12-09",
            "campeonato": "Mundial de Clubes",
            "competicao_slug": "mundial-de-clubes",
            "name": f"{away_team} vs {home_team}",
            "match_label": f"{home_team} vs {away_team}",
            "home_team": home_team,
            "away_team": away_team,
            "home_logo": ESCUDOS_CLUBES.get(home_team, ""),
            "away_logo": ESCUDOS_CLUBES.get(away_team, ""),
            "escudo_mandante": ESCUDOS_CLUBES.get(home_team, ""),
            "escudo_visitante": ESCUDOS_CLUBES.get(away_team, ""),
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
            "descricao_status": estado["descricao_status"],
            "cor_status": estado["cor_status"],
            "cor": estado["cor"],
            "badge_color": estado["badge_color"],
            "cor_hex": estado["cor_hex"],
            "ao_vivo": estado["ao_vivo"],
            "encerrado": estado["encerrado"],
            "exibicao_centro": estado["exibicao_centro"],
            "placar": estado["placar"],
            "details": f"Mundial de Clubes • {local_partida} • {info_dia['texto_chamada']}",
        }
    ]


class SportsService:
    @staticmethod
    def listar_competicoes_engatilhadas() -> Dict[str, Any]:
        return COMPETICOES_2027_ENGATILHADAS

    @staticmethod
    def fetch_sport_data(sport: str) -> List[Dict[str, Any]]:
        slug = _normalizar_slug_competicao(sport)

        # Foco atual: apenas Mundial de Clubes ativo para o jogo de amanhã (virando para hoje à 0h)
        if slug == "mundial-de-clubes":
            return _jogos_mundial_de_clubes()

        # Competições engatilhadas para 2027 (prontas para ativar após o jogo do Mundial)
        if slug in COMPETICOES_2027_ENGATILHADAS:
            config_comp = COMPETICOES_2027_ENGATILHADAS[slug]
            if not config_comp.get("ativo"):
                return []
            return list(config_comp.get("jogos", []))

        url = SPORTS_ENDPOINTS.get(sport.lower())
        if not url:
            return []

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            events = data.get("events", [])
            formatted_games: List[Dict[str, Any]] = []
            now = datetime.now(TZ_SAO_PAULO)

            for event in events:
                competitions = event.get("competitions", [{}])
                competition = competitions[0] if competitions else {}
                competitors = competition.get("competitors", [])

                home_team = "Mandante"
                away_team = "Visitante"
                for comp in competitors:
                    if comp.get("homeAway") == "home":
                        home_team = comp.get("team", {}).get("displayName", "Mandante")
                    elif comp.get("homeAway") == "away":
                        away_team = comp.get("team", {}).get("displayName", "Visitante")

                match_name = f"{away_team} vs {home_team}"
                status_obj = event.get("status", {})
                status_type = status_obj.get("type", {})
                status_name = status_type.get("name", "").lower()
                display_clock = status_obj.get("displayClock", "")
                date_str = event.get("date", "")

                final_status = "Agendado"
                estado_partida = "Agendado"
                descricao_status = "Agendado"
                aba = "agendados"
                exibicao_centro = "vs"
                ao_vivo = False
                encerrado = False
                cor_info = CORES_STATUS["neutro"]

                if status_name in ["status_final", "final", "completed"]:
                    final_status = "Encerrado"
                    estado_partida = "Partida finalizada"
                    descricao_status = "Encerrado • Partida finalizada"
                    aba = "encerrados"
                    ao_vivo = False
                    encerrado = True
                    cor_info = CORES_STATUS["gelo"]
                elif "halftime" in status_name or "intermission" in status_name or "interval" in status_name:
                    final_status = "Intervalo"
                    estado_partida = "Intervalo"
                    descricao_status = "Intervalo"
                    aba = "ao_vivo"
                    exibicao_centro = "0 x 0"
                    ao_vivo = True
                    cor_info = CORES_STATUS["amarelo"]
                elif status_name in ["status_in_progress", "live", "in-progress"] or status_type.get("state") == "in":
                    final_status = f"Em andamento ({display_clock})" if display_clock else "Em andamento"
                    estado_partida = "Em andamento"
                    descricao_status = final_status
                    aba = "ao_vivo"
                    exibicao_centro = "0 x 0"
                    ao_vivo = True
                    cor_info = CORES_STATUS["verde"]
                elif date_str:
                    try:
                        game_time = datetime.fromisoformat(date_str.replace("Z", "+00:00")).astimezone(TZ_SAO_PAULO)
                        pre_game_time = game_time - ANTECEDENCIA_AO_VIVO

                        if now >= pre_game_time and now < game_time:
                            final_status = "Ao vivo (Aguardando início)"
                            estado_partida = "Em andamento"
                            descricao_status = final_status
                            aba = "ao_vivo"
                            exibicao_centro = "0 x 0"
                            ao_vivo = True
                            cor_info = CORES_STATUS["verde"]
                        elif now >= game_time:
                            final_status = "Em andamento"
                            estado_partida = "Em andamento"
                            descricao_status = final_status
                            aba = "ao_vivo"
                            exibicao_centro = "0 x 0"
                            ao_vivo = True
                            cor_info = CORES_STATUS["verde"]
                        else:
                            final_status = "Agendado"
                            estado_partida = "Agendado"
                            descricao_status = "Agendado"
                            aba = "agendados"
                            exibicao_centro = "vs"
                            cor_info = CORES_STATUS["neutro"]
                    except Exception:
                        final_status = "Agendado"
                        estado_partida = "Agendado"
                        descricao_status = "Agendado"
                        cor_info = CORES_STATUS["neutro"]

                formatted_games.append({
                    "id": str(event.get("id")),
                    "campeonato": sport,
                    "name": match_name,
                    "home_team": home_team,
                    "away_team": away_team,
                    "home_logo": ESCUDOS_CLUBES.get(home_team, ""),
                    "away_logo": ESCUDOS_CLUBES.get(away_team, ""),
                    "date": date_str,
                    "aba": aba,
                    "status": final_status,
                    "estado_partida": estado_partida,
                    "descricao_status": descricao_status,
                    "cor_status": cor_info["cor_status"],
                    "cor": cor_info["cor"],
                    "badge_color": cor_info["badge_color"],
                    "cor_hex": cor_info["cor_hex"],
                    "ao_vivo": ao_vivo,
                    "encerrado": encerrado,
                    "exibicao_centro": exibicao_centro,
                    "details": event.get("shortName", ""),
                })

            return formatted_games
        except requests.exceptions.RequestException as e:
            return [{"id": "error", "name": f"Erro ao buscar dados: {str(e)}", "date": "", "status": "failed"}]
