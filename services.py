from datetime import datetime, timedelta
from typing import Any, Dict, Optional
from zoneinfo import ZoneInfo

TZ_BR = ZoneInfo("America/Sao_Paulo")


class MatchAgendaFormatter:
    @classmethod
    def _parse_inicio_br(cls, raw: Dict[str, Any]) -> Optional[datetime]:
        inicio = raw.get("_inicio_dt") or raw.get("data_hora")
        if isinstance(inicio, datetime):
            dt = inicio
        elif isinstance(inicio, str) and inicio.strip():
            try:
                dt = datetime.fromisoformat(inicio.strip())
            except ValueError:
                return None
        else:
            return None

        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=TZ_BR)
        return dt.astimezone(TZ_BR)

    @classmethod
    def formatar_agenda(
        cls,
        raw: Dict[str, Any],
        jogo: Dict[str, Any],
        agora_br: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        agora = (agora_br or datetime.now(TZ_BR)).astimezone(TZ_BR)
        inicio_br = cls._parse_inicio_br(raw)

        estadio = (
            raw.get("estadio")
            or raw.get("venue")
            or raw.get("local")
            or jogo.get("local")
            or "Estádio a definir"
        )

        if inicio_br:
            data_str = inicio_br.strftime("%d/%m/%Y")
            horario_str = inicio_br.strftime("%H:%M")
            data_iso = inicio_br.strftime("%Y-%m-%d")

            # Meia-noite (00:00) do dia do jogo em diante -> "Hoje"
            # Até 24h antes do início da partida -> "Amanhã"
            # Caso contrário -> data formatada da partida (ex: 17/02/2027)
            if agora.date() == inicio_br.date():
                dia_label = "Hoje"
            elif (inicio_br - timedelta(hours=24)) <= agora < inicio_br:
                dia_label = "Amanhã"
            else:
                dia_label = data_str

            jogo["data_iso"] = data_iso
            jogo["data_partida"] = data_str
            jogo["dia_label"] = dia_label
            jogo["horario"] = horario_str
            jogo["estadio"] = estadio
            jogo["local"] = estadio
            jogo["venue"] = estadio
            jogo["data_texto"] = f"{dia_label} - {horario_str}"
            jogo["date"] = jogo["data_texto"]
            jogo["resumo_agenda"] = f"{dia_label} às {horario_str} • {estadio}"
        else:
            horario_fallback = str(raw.get("horario") or "A definir")
            jogo["dia_label"] = str(raw.get("dia_label") or "Data a definir")
            jogo["horario"] = horario_fallback
            jogo["estadio"] = estadio
            jogo["local"] = estadio
            jogo["venue"] = estadio
            jogo["resumo_agenda"] = f"{jogo['dia_label']} • {horario_fallback} • {estadio}"

        return jogo
