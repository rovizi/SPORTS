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
