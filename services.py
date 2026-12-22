PRE_LIBERTADORES_2027_JOGOS: List[Dict[str, Any]] = [
    # --- 2ª FASE: BRASILEIROS ---
    {
        "id": "pre-lib-2027-2f-everton-santos-ida",
        "fase": "2a_fase",
        "home_team": "Everton",
        "away_team": "Santos",
        "inicio_iso": "2027-02-16T21:30:00-03:00",
        "local": "Estádio Sausalito, Viña del Mar",
    },
    {
        "id": "pre-lib-2027-2f-santos-everton-volta",
        "fase": "2a_fase",
        "home_team": "Santos",
        "away_team": "Everton",
        "inicio_iso": "2027-02-23T21:30:00-03:00",
        "local": "Vila Belmiro, Santos",
    },
    # --- 2ª FASE: OUTRAS CHAVES CONFIRMADAS ---
    {
        "id": "pre-lib-2027-2f-rivadavia-strongest-ida",
        "fase": "2a_fase",
        "home_team": "Independiente Rivadavia",
        "away_team": "The Strongest",
        "inicio_iso": "2027-02-16T21:30:00-03:00",
        "local": "Estádio Bautista Gargantini, Mendoza",
    },
    {
        "id": "pre-lib-2027-2f-strongest-rivadavia-volta",
        "fase": "2a_fase",
        "home_team": "The Strongest",
        "away_team": "Independiente Rivadavia",
        "inicio_iso": "2027-02-23T21:30:00-03:00",
        "local": "Estádio Hernando Siles, La Paz",
    },
    {
        "id": "pre-lib-2027-2f-coquimbo-america-cali-ida",
        "fase": "2a_fase",
        "home_team": "Coquimbo Unido",
        "away_team": "América de Cali",
        "inicio_iso": "2027-02-17T21:30:00-03:00",
        "local": "Coquimbo",
    },
    {
        "id": "pre-lib-2027-2f-america-cali-coquimbo-volta",
        "fase": "2a_fase",
        "home_team": "América de Cali",
        "away_team": "Coquimbo Unido",
        "inicio_iso": "2027-02-24T21:30:00-03:00",
        "local": "Cali",
    },
]

COMPETICOES_2027_ENGATILHADAS: Dict[str, Dict[str, Any]] = {
    "copa-do-brasil": {"nome": "Copa do Brasil", "temporada": 2027, "ativo": False, "jogos": []},
    "libertadores": {
        "nome": "Libertadores",
        "etapa": "Pré-Libertadores",
        "temporada": 2027,
        "ativo": True,
        "clubes_pre_libertadores": list(ESCUDOS_PRE_LIBERTADORES_2027.keys()),
        "jogos": PRE_LIBERTADORES_2027_JOGOS,
    },
    "copa-sul-americana": {"nome": "Copa Sul-Americana", "temporada": 2027, "ativo": False, "jogos": []},
}
