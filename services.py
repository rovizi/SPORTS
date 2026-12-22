ESCUDOS_PRE_LIBERTADORES_2027: Dict[str, str] = {
    "Santos": "https://i.postimg.cc/Ghnn4wZq/santos-fc.png",
    "Athletico-PR": "https://i.postimg.cc/CMHms3Rb/athletico-paranaense-logo-png-seeklogo-361913.png",
    "Montevideo City Torque": "https://i.postimg.cc/SNP86dfz/3.png",
    "América de Cali": "https://i.postimg.cc/Ls3nb3LC/32b80dede4853f5173e095aa1e3e65e8.png",
    "Aucas": "https://i.postimg.cc/SxTy21L9/6017.png",
    "Recoleta": "https://i.postimg.cc/CLMTGHxh/22517.png",
    "Deportivo La Guaira": "https://i.postimg.cc/fbcBqpHz/ab91b23ef07b3cbc3d7cd77e75fc7367.jpg",
    "Atlético Nacional": "https://i.postimg.cc/kGBNCpyy/Atletico-Nacional.png",
    "Libertad": "https://i.postimg.cc/1tTnG5py/Club-Libertad.png",
    "Nacional-URU": "https://i.postimg.cc/d3ynM0vR/Club-Nacional-de-Football-logo-(2012-2018).png",
    "Coquimbo Unido": "https://i.postimg.cc/xjzP1cDC/Coquimbo-Unido.png",
    "Deportivo Táchira": "https://i.postimg.cc/N02Kk2x5/deportivo-tachira-fc-logo-png-seeklogo-241640.png",
    "Independiente Rivadavia": "https://i.postimg.cc/zv2NQ0zb/escudo-oficial.png",
    "Universidad Católica-EQU": "https://i.postimg.cc/s2rkwtYH/Escudo-universidad-catolica-chile.png",
    "Everton": "https://i.postimg.cc/9X7vHmLD/Everton-FC-logo-2014.png",
    "Melgar": "https://i.postimg.cc/NFycXRt2/images.png",
    "The Strongest": "https://i.postimg.cc/L8DzqP80/i.png",
    "Real Potosí": "https://i.postimg.cc/zXRWkMXg/i-(1).png",
    "Sport Huancayo": "https://i.postimg.cc/hG41MrYg/i-(2).png",
}

PRE_LIBERTADORES_2027_JOGOS: List[Dict[str, Any]] = [
    # Preencher com os confrontos reais:
    # {
    #     "id": "pre-lib-2027-...",
    #     "fase": "1a_fase",  # ou "2a_fase"
    #     "home_team": "...",
    #     "away_team": "...",
    #     "inicio_iso": "2027-02-XXT21:30:00-03:00",
    #     "local": "...",
    # }
]


def obter_escudo_pre_libertadores(time_nome: str, logo_espn: Optional[str] = None) -> str:
    chave = (time_nome or "").strip()
    if chave in ESCUDOS_PRE_LIBERTADORES_2027 and ESCUDOS_PRE_LIBERTADORES_2027[chave]:
        return ESCUDOS_PRE_LIBERTADORES_2027[chave]

    normalizado = chave.lower()
    for nome_oficial, url in ESCUDOS_PRE_LIBERTADORES_2027.items():
        if nome_oficial.lower() == normalizado:
            return url

    return logo_espn or ""


def listar_pre_libertadores_2027(agora: Optional[datetime] = None) -> List[Dict[str, Any]]:
    ref = agora or datetime.now(TZ_SAO_PAULO)
    resultado: List[Dict[str, Any]] = []
    for jogo in PRE_LIBERTADORES_2027_JOGOS:
        home_team = jogo["home_team"]
        away_team = jogo["away_team"]
        inicio_dt = _para_sp(jogo["inicio_iso"])
        info_dia = _resolver_dia_relativo(inicio_dt, ref)
        estado = _resolver_estado_partida(
            inicio_iso=jogo["inicio_iso"],
            home_score_90=PLACAR_FALLBACK_HOME,
            away_score_90=PLACAR_FALLBACK_AWAY,
            home_score_atual=PLACAR_FALLBACK_HOME,
            away_score_atual=PLACAR_FALLBACK_AWAY,
            dados_live=None,
        )
        resultado.append({
            "id": jogo["id"],
            "campeonato": "Pré-Libertadores",
            "competicao_slug": "libertadores",
            "temporada": 2027,
            "fase": jogo.get("fase"),
            "home_team": home_team,
            "away_team": away_team,
            "home_logo": obter_escudo_pre_libertadores(home_team),
            "away_logo": obter_escudo_pre_libertadores(away_team),
            "escudo_mandante": obter_escudo_pre_libertadores(home_team),
            "escudo_visitante": obter_escudo_pre_libertadores(away_team),
            "local": jogo.get("local") or "",
            "data": inicio_dt.strftime("%d/%m/%Y"),
            "horario": inicio_dt.strftime("%H:%M"),
            "dia_relativo": info_dia["dia_relativo"],
            "rotulo_dia": info_dia["rotulo_dia"],
            "texto_chamada": info_dia["texto_chamada"],
            "data_horario_formatado": f"{inicio_dt.strftime('%d/%m/%Y')} às {inicio_dt.strftime('%H:%M')}",
            "date": inicio_dt.isoformat(),
            **estado,
        })
    return resultado
