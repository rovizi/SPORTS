# 🏆 Sports API

API em Python desenvolvida com **FastAPI** para buscar dados em tempo real de placares e partidas de diferentes modalidades esportivas utilizando os endpoints públicos oficiais da ESPN.

## 🚀 Endpoints Disponíveis

A API roda na URL base: `https://sports-ftvp.onrender.com/`

### Rotas Principais:
* **Status da API (Raiz):** `GET /`
* **Basquete:** `GET /sports/basketball`
* **Vôlei:** `GET /sports/volleyball`
* **Tênis:** `GET /sports/tennis`
* **Golfe:** `GET /sports/golf`

---

## ⚙️ Funcionalidades e Regras de Status
A API processa automaticamente os horários e estados das partidas para retornar os seguintes status organizados:
- **Agendado:** Partidas futuras.
- **Ao vivo (Aguardando início):** Jogos que entraram nos 10 minutos finais antes do início.
- **Em andamento:** Partidas ativas (incluindo o relógio oficial quando fornecido pela fonte).
- **Intervalo:** Jogos em período de descanso regulamentar.
- **Encerrado:** Partidas finalizadas.

---

## 🛠️ Tecnologias Utilizadas
- **Python**
- **FastAPI**
- **Uvicorn**
- **Requests**
