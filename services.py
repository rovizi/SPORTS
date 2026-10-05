# services.py
import requests
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any
from config import SPORTS_ENDPOINTS

class SportsService:
    @staticmethod
    def fetch_sport_data(sport: str) -> List[Dict[str, Any]]:
        url = SPORTS_ENDPOINTS.get(sport.lower())
        if not url:
            return []
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            events = data.get("events", [])
            formatted_games = []
            
            now = datetime.now(timezone.utc)
            
            for event in events:
                # Extrai os nomes dos competidores/adversários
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
                
                # Status e relógio da partida
                status_obj = event.get("status", {})
                status_type = status_obj.get("type", {})
                status_name = status_type.get("name", "").lower()
                display_clock = status_obj.get("displayClock", "")
                
                date_str = event.get("date", "")
                
                final_status = "Agendado"
                
                # 1. Encerrado
                if status_name in ["status_final", "final", "completed"]:
                    final_status = "Encerrado"
                # 2. Intervalo
                elif "halftime" in status_name or "intermission" in status_name or "interval" in status_name:
                    final_status = "Intervalo"
                # 3. Em andamento (com relógio se houver)
                elif status_name in ["status_in_progress", "live", "in-progress"] or status_type.get("state") == "in":
                    if display_clock:
                        final_status = f"Em andamento ({display_clock})"
                    else:
                        final_status = "Em andamento"
                elif date_str:
                    try:
                        game_time = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                        pre_game_time = game_time - timedelta(minutes=10)
                        
                        # 4. 10 minutos antes (Vai para a aba Ao Vivo aguardando)
                        if now >= pre_game_time and now < game_time:
                            final_status = "Ao vivo (Aguardando início)"
                        elif now >= game_time:
                            final_status = "Em andamento"
                        else:
                            final_status = "Agendado"
                    except Exception:
                        final_status = "Agendado"
                
                formatted_games.append({
                    "id": str(event.get("id")),
                    "name": match_name,
                    "home_team": home_team,
                    "away_team": away_team,
                    "date": date_str,
                    "status": final_status,
                    "details": event.get("shortName", "")
                })
                
            return formatted_games
        except requests.exceptions.RequestException as e:
            return [{"id": "error", "name": f"Erro ao buscar dados: {str(e)}", "date": "", "status": "failed"}]
