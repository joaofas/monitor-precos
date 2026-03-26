# 🛒 Monitor de Preços — Mercado Livre

Pipeline completo de coleta, armazenamento e monitoramento de preços do Mercado Livre com alertas automáticos via Telegram.

![Dashboard](docs/dashboard.png)

---

## 📌 Sobre o projeto

Este projeto foi desenvolvido como um exercício completo de engenharia de dados — do scraping ao dashboard — sem usar dados prontos do Kaggle. Todos os dados são coletados em tempo real diretamente do Mercado Livre.

O pipeline monitora produtos escolhidos pelo usuário, registra o histórico de preços e dispara um alerta automático no Telegram sempre que o preço atingir um novo mínimo histórico.

---

## 🏗️ Arquitetura

```
Prefect (agendamento a cada 6h)
    └── scraper.py
          ├── httpx + BeautifulSoup → coleta preço no ML
          ├── psycopg → salva no PostgreSQL
          └── verifica mínimo histórico
                └── Telegram Bot API → dispara alerta

PostgreSQL → Metabase → Dashboard
```

---

## 🛠️ Stack

| Camada | Tecnologia |
|---|---|
| Scraping | Python, httpx, BeautifulSoup |
| Banco de dados | PostgreSQL 16 |
| Orquestração | Prefect 3 |
| Dashboard | Metabase |
| Alerta | Telegram Bot API |
| Infra | Docker + Docker Compose |

---

## 📊 Funcionalidades

- Coleta automática de preços a cada 6 horas
- Histórico completo de preços em série temporal
- Alerta via Telegram quando o preço atinge mínimo histórico
- Dashboard com histórico, último preço e total de coletas
- Suporte a múltiplos produtos simultâneos

---

## 🚀 Como rodar

### Pré-requisitos
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Python 3.11+

### 1. Clone o repositório
```bash
git clone https://github.com/joaofas/monitor-precos.git
cd monitor-precos
```

### 2. Configure as variáveis de ambiente
```bash
cp .env.example .env
```
Preencha o `.env` com seu token do Telegram:
```
TELEGRAM_BOT_TOKEN=seu_token_aqui
TELEGRAM_CHAT_ID=seu_chat_id_aqui
```

### 3. Instale as dependências Python
```bash
pip install -r requirements.txt
```

### 4. Suba os containers
```bash
docker compose up -d
```

### 5. Inicie o agendamento
```bash
cd src
python flow.py
```

### Ou use os scripts prontos
- **Windows:** clique duplo em `START.bat` para iniciar, `STOP.bat` para parar

---

## 🖥️ Interfaces

| Interface | URL |
|---|---|
| Prefect UI | http://localhost:4200 |
| Metabase | http://localhost:3000 |

---

## 📁 Estrutura do projeto

```
monitor-precos/
├── docker-compose.yml      # Infraestrutura completa
├── init.sql                # Schema do banco
├── requirements.txt        # Dependências Python
├── START.bat               # Iniciar tudo (Windows)
├── STOP.bat                # Parar tudo (Windows)
├── .env.example            # Template de variáveis
├── .gitignore
├── docs/
│   └── dashboard.png       # Print do dashboard
└── src/
    ├── scraper.py          # Coleta e salva os dados
    └── flow.py             # Agendamento com Prefect
```

---

## 🗄️ Modelo de dados

```sql
produtos    -- produtos monitorados (url, nome)
coletas     -- histórico de preços (série temporal)
alertas     -- registro de alertas disparados
```

Views prontas para o dashboard:
- `v_ultimo_preco` — último preço coletado por produto
- `v_minimo_historico` — menor, maior e média histórica por produto

---

## 💡 O que aprendi

- Como estruturar um pipeline de dados real do zero
- Scraping de páginas dinâmicas com tratamento de dados sujos
- Modelagem de série temporal em PostgreSQL
- Orquestração de tarefas com Prefect 3
- Containerização de múltiplos serviços com Docker Compose

---

## 👤 Autor

**João Fas**
- GitHub: [@joaofas](https://github.com/joaofas)

---

## 📄 Licença

MIT
