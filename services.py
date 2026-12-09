# -*- coding: utf-8 -*-

"""
services.py - API Esportes
Foco atual: Mundial de Clubes (Palmeiras vs Toluca - 09/12/2026 às 14:00 BRT, Estádio Jassim Bin Hamad - Doha, Catar).
Inclui:
- Retorno de todos os gols da partida (lista geral, por time, placar automático e resumo).
- Permanece na aba "ao_vivo" até o encerramento (sem aba "Intervalo").
- 1º tempo: 0' a 45' + acréscimos -> verde (#22c55e)
- Intervalo: permanece em "ao_vivo" com destaque "Intervalo" -> amarelo (#eab308)
- 2º tempo: 45' a 90' + acréscimos -> verde (#22c55e)
- Encerrado: vai para "encerrados" -> gelo (#e2e8f0)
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

# Tempos e acréscimos configuráveis (em minutos)
MINUTOS_1T = 45
ACRESCIMOS_1T = 2
DURACAO_INTERVALO_MIN = 15
MINUTOS_2T = 45  # Vai de 45' até 90'
ACRESCIMOS_2T = 5

# Controles manuais opcionais
INTERVALO_MANUAL: Optional[bool] = None  # True força intervalo, False força 2º tempo, None usa o relógio
ENCERRADO_MANUAL: bool = False

# ==============================================================================
# LISTA DE GOLS DA PARTIDA (PALMEIRAS X TOLUCA)
# Basta adicionar cada gol aqui conforme acontecer no jogo.
# Exemplo de item:
# {
#     "time": "Palmeiras",        # "Palmeiras" ou "Toluca"
#     "jogador": "Estêvão",
#     "minuto": "18'",
#     "periodo": "1º Tempo",      # "1º Tempo", "2º Tempo" ou "Prorrogação"
#     "tipo": "Normal",           # "Normal", "Pênalti", "Falta", "Gol contra"
# },
# ==============================================================================
GOLS_PALMEIRAS_TOLUCA: List[Dict[str, str]] = [
    # Adicione os gols aqui conforme saírem na partida
]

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


def _processar_gols_partida(
    gols_brutos: List[Dict[str, str]],
    home_team: str,
    away_team: str,
) -> Dict[str, Any]:
    gols_home = 0
    gols_away = 0
    lista_formatada: List[Dict[str, Any]] = []
    lista_home: List[Dict[str, Any]] = []
    lista_away: List[Dict[str, Any]] = []

    for indice, gol in enumerate(gols_brutos, start=1):
        time_gol = (gol.get("time") or gol.get("team") or "").strip()
        jogador = (gol.get("jogador") or gol.get("player") or "Gol").strip()
        minuto = str(gol.get("minuto") or gol.get("minute") or "").strip()
        periodo = (gol.get("periodo") or "").strip()
        tipo = (gol.get("tipo") or "Normal").strip()

        lado = "home"
        if time_gol.lower() == home_team.lower():
            gols_home += 1
            lado = "home"
            time_normalizado = home_team
        elif time_gol.lower() == away_team.lower():
            gols_away += 1
            lado = "away"
            time_normalizado = away_team
        else:
            time_normalizado = time_gol

        placar_momento = f"{gols_home} x {gols_away}"
        descricao_gol = f"{jogador} ({minuto})" if minuto else jogador
        if tipo and tipo.lower() != "normal":
            descricao_gol = f"{descricao_gol} [{tipo}]"

        item_gol = {
            "ordem": indice,
            "lado": lado,
            "time": time_normalizado,
            "team": time_normalizado,
            "escudo": ESCUDOS_CLUBES.get(time_normalizado, ""),
            "jogador": jogador,
            "player": jogador,
            "minuto": minuto,
            "minute": minuto,
            "periodo": periodo,
            "tipo": tipo,
            "placar_momento": placar_momento,
            "descricao": f"{time_normalizado}: {descricao_gol}",
        }
        lista_formatada.append(item_gol)
        if lado == "home":
            lista_home.append(item_gol)
        else:
            lista_away.append(item_gol)

    placar_final = f"{gols_home} x {gols_away}"
    resumo_gols = " • ".join(item["descricao"] for item in lista_formatada) if lista_formatada else "Sem gols"

    return {
        "placar": placar_final,
        "home_score": gols_home,
        "away_score": gols_away,
        "total_gols": len(lista_formatada),
        "gols": lista_formatada,
        "goals": lista_formatada,
        "gols_mandante": lista_home,
        "gols_visitante": lista_away,
        "resumo_gols": resumo_gols,
    }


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


def _formatar_relogio_tempo(
    minuto_base: int,
    minuto_limite: int,
    minutos_decorridos_no_periodo: int,
    segundos_no_minuto: int,
) -> str:
    minuto_atual = minuto_base + minutos_decorridos_no_periodo
    if minuto_atual <= minuto_limite:
        return f"{minuto_atual:02d}:{segundos_no_minuto:02d}"
    acrescimo = minuto_atual - minuto_limite
    return f"{minuto_limite}+{acrescimo}' ({segundos_no_minuto:02d}s)"


def _estado_encerrado_gelo(placar_atual: Optional[str] = "0 x 0") -> Dict[str, Any]:
    placar = placar_atual or "0 x 0"
    return {
        "aba": "encerrados",
        "status": "Encerrado",
        "estado_partida": "Partida finalizada",
        "periodo": "encerrado",
        "tempo_jogo": "FT",
        "cronometro": "90'",
        "acrescimos": 0,
        "mensagem_topo": "Partida finalizada",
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
) -> Dict[str, Any]:
    if ENCERRADO_MANUAL:
        return _estado_encerrado_gelo(placar_atual)

    if not inicio_iso:
        return {
            "aba": "agendados",
            "status": "Agendado",
            "estado_partida": "Agendado",
            "periodo": "agendado",
            "tempo_jogo": None,
            "cronometro": None,
            "acrescimos": 0,
            "mensagem_topo": None,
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
    total_1t_com_acrescimos = MINUTOS_1T + ACRESCIMOS_1T
    fim_1t = inicio + timedelta(minutes=total_1t_com_acrescimos)
    fim_intervalo = fim_1t + timedelta(minutes=DURACAO_INTERVALO_MIN)
    total_2t_com_acrescimos = MINUTOS_2T + ACRESCIMOS_2T
    fim_jogo = fim_intervalo + timedelta(minutes=total_2t_com_acrescimos)

    placar = placar_atual or "0 x 0"

    if agora < janela_abertura:
        return {
            "aba": "agendados",
            "status": "Agendado",
            "estado_partida": "Agendado",
            "periodo": "agendado",
            "tempo_jogo": None,
            "cronometro": None,
            "acrescimos": 0,
            "mensagem_topo": None,
            "descricao_status": "Agendado",
            "exibicao_centro": "vs",
            "placar": None,
            "ao_vivo": False,
            "encerrado": False,
            **CORES_STATUS["neutro"],
        }

    if janela_abertura <= agora < inicio:
        segundos_faltando = max(0, int((inicio - agora).total_seconds()))
        mins_faltando = segundos_faltando // 60
        segs_faltando = segundos_faltando % 60
        return {
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "Ao vivo (Aguardando início)",
            "periodo": "pre_jogo",
            "tempo_jogo": "Pré-jogo",
            "cronometro": f"-{mins_faltando:02d}:{segs_faltando:02d}",
            "acrescimos": 0,
            "mensagem_topo": "Ao vivo • Começa em breve",
            "descricao_status": "Ao vivo (Aguardando início)",
            "exibicao_centro": placar,
            "placar": placar,
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    em_intervalo = (
        INTERVALO_MANUAL is True
        or (INTERVALO_MANUAL is None and fim_1t <= agora < fim_intervalo)
    )

    if em_intervalo:
        return {
            "aba": "ao_vivo",
            "status": "Intervalo",
            "estado_partida": "Intervalo",
            "periodo": "intervalo",
            "tempo_jogo": "Intervalo",
            "cronometro": "INT",
            "acrescimos": 0,
            "mensagem_topo": "Intervalo",
            "descricao_status": "Ao vivo • Intervalo",
            "exibicao_centro": placar,
            "placar": placar,
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["amarelo"],
        }

    if agora < fim_1t and INTERVALO_MANUAL is not False:
        decorrido = agora - inicio
        total_segs = max(0, int(decorrido.total_seconds()))
        mins_passados = total_segs // 60
        segs_no_min = total_segs % 60
        acrescimo_atual = max(0, mins_passados - MINUTOS_1T)
        cronometro = _formatar_relogio_tempo(
            minuto_base=0,
            minuto_limite=MINUTOS_1T,
            minutos_decorridos_no_periodo=mins_passados,
            segundos_no_minuto=segs_no_min,
        )
        return {
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "1º Tempo",
            "periodo": "1_tempo",
            "tempo_jogo": "1º Tempo",
            "cronometro": cronometro,
            "acrescimos": acrescimo_atual,
            "mensagem_topo": f"1º Tempo • {cronometro}",
            "descricao_status": f"Em andamento • 1º Tempo ({cronometro})",
            "exibicao_centro": placar,
            "placar": placar,
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    base_2t = fim_intervalo if agora >= fim_intervalo else agora
    if agora <= fim_jogo:
        decorrido_2t = max(timedelta(0), agora - base_2t)
        total_segs_2t = int(decorrido_2t.total_seconds())
        mins_2t = total_segs_2t // 60
        segs_2t = total_segs_2t % 60
        acrescimo_2t = max(0, (MINUTOS_2T + mins_2t) - 90)
        cronometro_2t = _formatar_relogio_tempo(
            minuto_base=MINUTOS_2T,
            minuto_limite=90,
            minutos_decorridos_no_periodo=mins_2t,
            segundos_no_minuto=segs_2t,
        )
        return {
            "aba": "ao_vivo",
            "status": "Em andamento",
            "estado_partida": "2º Tempo",
            "periodo": "2_tempo",
            "tempo_jogo": "2º Tempo",
            "cronometro": cronometro_2t,
            "acrescimos": acrescimo_2t,
            "mensagem_topo": f"2º Tempo • {cronometro_2t}",
            "descricao_status": f"Em andamento • 2º Tempo ({cronometro_2t})",
            "exibicao_centro": placar,
            "placar": placar,
            "ao_vivo": True,
            "encerrado": False,
            **CORES_STATUS["verde"],
        }

    return _estado_encerrado_gelo(placar)


def _jogos_mundial_de_clubes() -> List[Dict[str, Any]]:
    home_team = "Palmeiras"
    away_team = "Toluca"
    local_partida = "Estádio Jassim Bin Hamad (Doha, Catar)"
    agora = datetime.now(TZ_SAO_PAULO)
    inicio_dt = datetime.fromisoformat(INICIO_PALMEIRAS_TOLUCA).astimezone(TZ_SAO_PAULO)

    dados_gols = _processar_gols_partida(GOLS_PALMEIRAS_TOLUCA, home_team, away_team)
    estado = _resolver_estado_partida(INICIO_PALMEIRAS_TOLUCA, placar_atual=dados_gols["placar"])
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
            "exibicao_centro": estado["exibicao_centro"],
            "placar": estado["placar"],
            "home_score": dados_gols["home_score"],
            "away_score": dados_gols["away_score"],
            "total_gols": dados_gols["total_gols"],
            "gols": dados_gols["gols"],
            "goals": dados_gols["goals"],
            "gols_mandante": dados_gols["gols_mandante"],
            "gols_visitante": dados_gols["gols_visitante"],
            "resumo_gols": dados_gols["resumo_gols"],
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

        if slug == "mundial-de-clubes":
            return _jogos_mundial_de_clubes()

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
                home_score = 0
                away_score = 0

                for comp in competitors:
                    score_val = int(comp.get("score") or 0) if str(comp.get("score") or "").isdigit() else 0
                    if comp.get("homeAway") == "home":
                        home_team = comp.get("team", {}).get("displayName", "Mandante")
                        home_score = score_val
                    elif comp.get("homeAway") == "away":
                        away_team = comp.get("team", {}).get("displayName", "Visitante")
                        away_score = score_val

                # Extrai gols dos detalhes da partida externa, quando disponíveis
                gols_externos: List[Dict[str, str]] = []
                for detalhe in competition.get("details", []):
                    if detalhe.get("scoringPlay"):
                        team_id = detalhe.get("team", {}).get("id")
                        time_nome = home_team
                        for comp in competitors:
                            if comp.get("team", {}).get("id") == team_id:
                                time_nome = comp.get("team", {}).get("displayName", home_team)
                        atletas = detalhe.get("athletesInvolved", [])
                        jogador_nome = atletas[0].get("displayName", "Gol") if atletas else "Gol"
                        minuto_str = detalhe.get("clock", {}).get("displayValue", "")
                        gols_externos.append({
                            "time": time_nome,
                            "jogador": jogador_nome,
                            "minuto": minuto_str,
                            "tipo": "Normal",
                        })

                dados_gols = _processar_gols_partida(gols_externos, home_team, away_team)
                if not gols_externos and (home_score or away_score):
                    dados_gols["home_score"] = home_score
                    dados_gols["away_score"] = away_score
                    dados_gols["placar"] = f"{home_score} x {away_score}"

                match_name = f"{away_team} vs {home_team}"
                status_obj = event.get("status", {})
                status_type = status_obj.get("type", {})
                status_name = status_type.get("name", "").lower()
                display_clock = status_obj.get("displayClock", "")
                date_str = event.get("date", "")

                final_status = "Agendado"
                estado_partida = "Agendado"
                periodo = "agendado"
                tempo_jogo = None
                cronometro = None
                mensagem_topo = None
                descricao_status = "Agendado"
                aba = "agendados"
                exibicao_centro = "vs"
                ao_vivo = False
                encerrado = False
                cor_info = CORES_STATUS["neutro"]

                if status_name in ["status_final", "final", "completed"]:
                    final_status = "Encerrado"
                    estado_partida = "Partida finalizada"
                    periodo = "encerrado"
                    tempo_jogo = "FT"
                    cronometro = display_clock or "90'"
                    mensagem_topo = "Partida finalizada"
                    descricao_status = "Encerrado • Partida finalizada"
                    aba = "encerrados"
                    exibicao_centro = dados_gols["placar"]
                    ao_vivo = False
                    encerrado = True
                    cor_info = CORES_STATUS["gelo"]
                elif "halftime" in status_name or "intermission" in status_name or "interval" in status_name:
                    final_status = "Intervalo"
                    estado_partida = "Intervalo"
                    periodo = "intervalo"
                    tempo_jogo = "Intervalo"
                    cronometro = "INT"
                    mensagem_topo = "Intervalo"
                    descricao_status = "Ao vivo • Intervalo"
                    aba = "ao_vivo"
                    exibicao_centro = dados_gols["placar"]
                    ao_vivo = True
                    cor_info = CORES_STATUS["amarelo"]
                elif status_name in ["status_in_progress", "live", "in-progress"] or status_type.get("state") == "in":
                    final_status = "Em andamento"
                    estado_partida = "Em andamento"
                    periodo = "em_andamento"
                    tempo_jogo = "Em andamento"
                    cronometro = display_clock or "00:00"
                    mensagem_topo = f"Em andamento • {cronometro}"
                    descricao_status = mensagem_topo
                    aba = "ao_vivo"
                    exibicao_centro = dados_gols["placar"]
                    ao_vivo = True
                    cor_info = CORES_STATUS["verde"]
                elif date_str:
                    try:
                        game_time = datetime.fromisoformat(date_str.replace("Z", "+00:00")).astimezone(TZ_SAO_PAULO)
                        pre_game_time = game_time - ANTECEDENCIA_AO_VIVO

                        if now >= pre_game_time and now < game_time:
                            final_status = "Em andamento"
                            estado_partida = "Ao vivo (Aguardando início)"
                            periodo = "pre_jogo"
                            tempo_jogo = "Pré-jogo"
                            cronometro = "00:00"
                            mensagem_topo = "Ao vivo • Aguardando início"
                            descricao_status = mensagem_topo
                            aba = "ao_vivo"
                            exibicao_centro = dados_gols["placar"]
                            ao_vivo = True
                            cor_info = CORES_STATUS["verde"]
                        elif now >= game_time:
                            decorrido_segs = max(0, int((now - game_time).total_seconds()))
                            mins_corridos = decorrido_segs // 60
                            segs_corridos = decorrido_segs % 60
                            final_status = "Em andamento"
                            estado_partida = "Em andamento"
                            periodo = "em_andamento"
                            tempo_jogo = "Em andamento"
                            cronometro = f"{mins_corridos:02d}:{segs_corridos:02d}"
                            mensagem_topo = f"Em andamento • {cronometro}"
                            descricao_status = mensagem_topo
                            aba = "ao_vivo"
                            exibicao_centro = dados_gols["placar"]
                            ao_vivo = True
                            cor_info = CORES_STATUS["verde"]
                    except Exception:
                        final_status = "Agendado"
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
                    "periodo": periodo,
                    "tempo_jogo": tempo_jogo,
                    "cronometro": cronometro,
                    "acrescimos": 0,
                    "mensagem_topo": mensagem_topo,
                    "descricao_status": descricao_status,
                    "cor_status": cor_info["cor_status"],
                    "cor": cor_info["cor"],
                    "badge_color": cor_info["badge_color"],
                    "cor_hex": cor_info["cor_hex"],
                    "ao_vivo": ao_vivo,
                    "encerrado": encerrado,
                    "exibicao_centro": exibicao_centro,
                    "placar": dados_gols["placar"],
                    "home_score": dados_gols["home_score"],
                    "away_score": dados_gols["away_score"],
                    "total_gols": dados_gols["total_gols"],
                    "gols": dados_gols["gols"],
                    "goals": dados_gols["goals"],
                    "gols_mandante": dados_gols["gols_mandante"],
                    "gols_visitante": dados_gols["gols_visitante"],
                    "resumo_gols": dados_gols["resumo_gols"],
                    "details": event.get("shortName", ""),
                })

            return formatted_games
        except requests.exceptions.RequestException as e:
            return [{"id": "error", "name": f"Erro ao buscar dados: {str(e)}", "date": "", "status": "failed"}]
