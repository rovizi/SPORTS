# services.py
import requests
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
            
            for event in events:
                formatted_games.append({
                    "id": str(event.get("id")),
                    "name": event.get("name", "Partida sem nome"),
                    "date": event.get("date", ""),
                    "status": event.get("status", {}).get("type", {}).get("description", "Agendado"),
                    "details": event.get("shortName", "")
                })
                
            return formatted_games
        except requests.exceptions.RequestException as e:
            return [{"id": "error", "name": f"Erro ao buscar dados: {str(e)}", "date": "", "status": "failed"}]