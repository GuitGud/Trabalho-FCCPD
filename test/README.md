# Desafios Docker e Microsserviços

Repositório contendo 5 desafios práticos de Docker e Microsserviços.

## 📚 Índice de Desafios

| # | Desafio | Descrição | Pontuação |
|---|---------|-----------|-----------|
| 1 | [Containers em Rede](./desafio1/) | Comunicação entre containers via rede customizada | 20 pts |
| 2 | [Volumes e Persistência](./desafio2/) | Persistência de dados com volumes Docker | 20 pts |
| 3 | [Docker Compose](./desafio3/) | Orquestração de múltiplos serviços | 25 pts |
| 4 | [Microsserviços Independentes](./desafio4/) | Dois microsserviços comunicando via HTTP | 20 pts |
| 5 | [API Gateway](./desafio5/) | Gateway centralizando acesso a microsserviços | 25 pts |

## 🛠️ Tecnologias Utilizadas

- **Docker** & **Docker Compose**
- **Python** (Flask)
- **PostgreSQL**
- **Redis**
- **Nginx**

## 📋 Pré-requisitos

- Docker Desktop instalado
- PowerShell (Windows)
- Git

## 🚀 Como Executar

Cada desafio possui seu próprio script de execução:

```powershell
# Desafio 1
cd desafio1
.\run.ps1

# Desafio 2
cd desafio2
.\run.ps1

# Desafio 3
cd desafio3
.\run.ps1

# Desafio 4
cd desafio4
.\run.ps1

# Desafio 5
cd desafio5
.\run.ps1
```

## 📁 Estrutura do Repositório

```
├── desafio1/               # Containers em Rede
│   ├── Dockerfile.server
│   ├── Dockerfile.client
│   ├── run.ps1
│   └── README.md
│
├── desafio2/               # Volumes e Persistência
│   ├── docker-compose.yml
│   ├── run.ps1
│   └── README.md
│
├── desafio3/               # Docker Compose
│   ├── docker-compose.yml
│   ├── web/
│   ├── run.ps1
│   └── README.md
│
├── desafio4/               # Microsserviços Independentes
│   ├── docker-compose.yml
│   ├── users-service/
│   ├── aggregator-service/
│   ├── run.ps1
│   └── README.md
│
├── desafio5/               # API Gateway
│   ├── docker-compose.yml
│   ├── gateway/
│   ├── users-service/
│   ├── orders-service/
│   ├── run.ps1
│   └── README.md
│
└── README.md               # Este arquivo
```

## 📖 Resumo das Arquiteturas

### Desafio 1 - Rede Docker
```
[Nginx :8080] ◄── rede docker ──► [Cliente curl]
```

### Desafio 2 - Volumes
```
[PostgreSQL] ─── volume nomeado ───► [Dados persistentes]
```

### Desafio 3 - Docker Compose
```
[Flask :5000] ─► [PostgreSQL] + [Redis]
```

### Desafio 4 - Microsserviços
```
[Users :5001] ◄── HTTP ──► [Aggregator :5002]
```

### Desafio 5 - API Gateway
```
Cliente ─► [Gateway :8080] ─► [Users] + [Orders]
```

## 🧹 Limpeza Geral

```powershell
# Parar todos os containers do projeto
docker stop $(docker ps -q --filter "name=desafio")

# Remover containers
docker rm $(docker ps -aq --filter "name=desafio")

# Remover volumes
docker volume rm $(docker volume ls -q --filter "name=desafio")

# Remover redes
docker network rm $(docker network ls -q --filter "name=desafio")
```

## 👤 Autor

Guilherme Alcoforado Rabelo

## 📝 Licença

Este projeto é para fins educacionais, licença MIT.
