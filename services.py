# -*- coding: utf-8 -*-

"""
services.py - API Esportes
Foco atual: Mundial de Clubes (Palmeiras vs Toluca - 09/12/2026 às 14:00 BRT, Estádio Jassim Bin Hamad - Doha, Catar).
Engatilhados para 2027: Copa do Brasil, Libertadores e Copa Sul-Americana.
"""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo
import requests
from config import SPORTS_ENDPOINTS

TZ_SAO_PAULO = ZoneInfo("America/Sao_Paulo")
ANTECEDENCIA_AO_VIVO = timedelta(minutes=10)
DURACAO_ESTIMADA_JOGO = timedelta(hours=2, minutes=30)

INICIO_PALMEIRAS_TOLUCA = "2026-12-09T14:00:00-03:00"

ESCUDOS_CLUBES: Dict[str, str] = {
    "Palmeiras": "https://postimg.cc/64CsgfyW",
    "Toluca": "https://i.postimg.cc/TwZxfKcX/images-(1).png",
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
    """
    Calcula dinamicamente se a partida é hoje, amanhã ou em outra data,
    virando de 'amanhã' para 'hoje' automaticamente quando o dia vira em São Paulo.
    """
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


def _resolver_estado_partida(inicio_iso: Optional[str], placar_atual: Optional[str] = "0 x 0") -> Dict[str, Any]:
    if not inicio_iso:
        return {
            "aba": "agendados",
            "status": "Agendado",
            "exibicao_centro": "vs",
            "placar": None,
            "ao_vivo": False,
        }

    agora = datetime.now(TZ_SAO_PAULO)
    inicio = datetime.fromisoformat(inicio_iso)
    if inicio.tzinfo is None:
        inicio = inicio.replace(tzinfo=TZ_SAO_PAULO)
    else:
        inicio = inicio.astimezone(TZ_SAO_PAULO)

    janela_abertura = inicio - ANTECEDENCIA_AO_VIVO
    fim_estimado = inicio + DURACAO_ESTIMADA_JOGO

    if agora < janela_abertura:
        return {
            "aba": "agendados",
            "status": "Agendado",
            "exibicao_centro": "vs",
            "placar": None,
            "ao_vivo": False,
        }

    if janela_abertura <= agora < inicio:
        return {
            "aba": "ao_vivo",
            "status": "Ao vivo (Aguardando início)",
            "exibicao_centro": placar_atual or "0 x 0",
            "placar": placar_atual or "0 x 0",
            "ao_vivo": True,
        }

    if inicio <= agora <= fim_estimado:
        return {
            "aba": "ao_vivo",
            "status": "Em andamento",
            "exibicao_centro": placar_atual or "0 x 0",
            "placar": placar_atual or "0 x 0",
            "ao_vivo": True,
        }

    return {
        "aba": "encerrados",
        "status": "Encerrado",
        "exibicao_centro": placar_atual or "0 x 0",
        "placar": placar_atual or "0 x 0",
        "ao_vivo": False,
    }


def _jogos_mundial_de_clubes() -> List[Dict[str, Any]]:
    home_team = "Palmeiras"
    away_team = "Toluca"
    local_partida = "Estádio Jassim Bin Hamad (Doha, Catar)"
    agora = datetime.now(TZ_SAO_PAULO)
    inicio_dt = datetime.fromisoformat(INICIO_PALMEIRAS_TOLUCA).astimezone(TZ_SAO_PAULO)
    estado = _resolver_estado_partida(INICIO_PALMEIRAS_TOLUCA, "0 x 0")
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
            "ao_vivo": estado["ao_vivo"],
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
                aba = "agendados"
                exibicao_centro = "vs"
                ao_vivo = False

                if status_name in ["status_final", "final", "completed"]:
                    final_status = "Encerrado"
                    aba = "encerrados"
                elif "halftime" in status_name or "intermission" in status_name or "interval" in status_name:
                    final_status = "Intervalo"
                    aba = "ao_vivo"
                    exibicao_centro = "0 x 0"
                    ao_vivo = True
                elif status_name in ["status_in_progress", "live", "in-progress"] or status_type.get("state") == "in":
                    final_status = f"Em andamento ({display_clock})" if display_clock else "Em andamento"
                    aba = "ao_vivo"
                    exibicao_centro = "0 x 0"
                    ao_vivo = True
                elif date_str:
                    try:
                        game_time = datetime.fromisoformat(date_str.replace("Z", "+00:00")).astimezone(TZ_SAO_PAULO)
                        pre_game_time = game_time - ANTECEDENCIA_AO_VIVO

                        if now >= pre_game_time and now < game_time:
                            final_status = "Ao vivo (Aguardando início)"
                            aba = "ao_vivo"
                            exibicao_centro = "0 x 0"
                            ao_vivo = True
                        elif now >= game_time:
                            final_status = "Em andamento"
                            aba = "ao_vivo"
                            exibicao_centro = "0 x 0"
                            ao_vivo = True
                        else:
                            final_status = "Agendado"
                            aba = "agendados"
                            exibicao_centro = "vs"
                    except Exception:
                        final_status = "Agendado"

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
                    "ao_vivo": ao_vivo,
                    "exibicao_centro": exibicao_centro,
                    "details": event.get("shortName", ""),
                })

            return formatted_games
        except requests.exceptions.RequestException as e:
            return [{"id": "error", "name": f"Erro ao buscar dados: {str(e)}", "date": "", "status": "failed"}]
