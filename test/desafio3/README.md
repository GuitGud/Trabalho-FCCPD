# Desafio 3 — Docker Compose Orquestrando Serviços

## 📋 Objetivo

Usar Docker Compose para orquestrar múltiplos serviços dependentes (web, database, cache).

## 🏗️ Arquitetura

```
                           ┌─────────────────────────────────────────────────────────┐
                           │                desafio3-network                          │
                           │                                                          │
┌────────────────┐         │  ┌──────────────────┐                                   │
│    Cliente     │         │  │   desafio3-web   │                                   │
│  (navegador/   │  HTTP   │  │  ┌────────────┐  │    SQL        ┌────────────────┐ │
│    curl)       │────────────│  │   Flask    │  │──────────────►│  desafio3-db   │ │
│                │  :5000  │  │  │   :5000    │  │               │  ┌──────────┐  │ │
└────────────────┘         │  │  └─────┬──────┘  │               │  │PostgreSQL│  │ │
                           │  │        │         │               │  │  :5432   │  │ │
                           │  └────────┼─────────┘               │  └────┬─────┘  │ │
                           │           │                         │       │        │ │
                           │           │ Redis                   └───────┼────────┘ │
                           │           │                                 │          │
                           │  ┌────────▼─────────┐                       ▼          │
                           │  │  desafio3-cache  │            ┌──────────────────┐ │
                           │  │  ┌────────────┐  │            │ desafio3-db-data │ │
                           │  │  │   Redis    │  │            │     (volume)     │ │
                           │  │  │   :6379    │  │            └──────────────────┘ │
                           │  │  └─────┬──────┘  │                                  │
                           │  └────────┼─────────┘                                  │
                           │           │                                            │
                           │           ▼                                            │
                           │  ┌──────────────────┐                                  │
                           │  │desafio3-cache-data                                  │
                           │  │     (volume)     │                                  │
                           │  └──────────────────┘                                  │
                           └────────────────────────────────────────────────────────┘
```

## 📁 Estrutura de Arquivos

```
desafio3/
├── docker-compose.yml    # Orquestração dos 3 serviços
├── run.ps1               # Script de execução
├── README.md             # Esta documentação
└── web/
    ├── Dockerfile        # Imagem do serviço web
    ├── app.py            # Aplicação Flask
    └── requirements.txt  # Dependências Python
```

## 🔧 Serviços

### 1. Web (Flask API)
| Propriedade | Valor |
|-------------|-------|
| Container | `desafio3-web` |
| Porta | 5000 |
| Imagem | Custom (Python + Flask) |
| Dependências | db, cache |

**Endpoints:**
- `GET /` - Informações da API
- `GET /health` - Status dos serviços
- `GET /tarefas` - Listar tarefas
- `POST /tarefas` - Criar tarefa
- `GET /tarefas/<id>` - Obter tarefa
- `PUT /tarefas/<id>` - Atualizar tarefa
- `DELETE /tarefas/<id>` - Deletar tarefa
- `GET /stats` - Estatísticas (com cache)

### 2. Database (PostgreSQL)
| Propriedade | Valor |
|-------------|-------|
| Container | `desafio3-db` |
| Porta | 5433 (externa) / 5432 (interna) |
| Imagem | `postgres:15-alpine` |
| Volume | `desafio3-db-data` |

### 3. Cache (Redis)
| Propriedade | Valor |
|-------------|-------|
| Container | `desafio3-cache` |
| Porta | 6379 |
| Imagem | `redis:7-alpine` |
| Volume | `desafio3-cache-data` |

## 🚀 Instruções de Execução

### Execução Rápida
```powershell
cd desafio3
.\run.ps1
```

### Execução Manual
```powershell
# Subir todos os serviços
docker-compose up -d --build

# Verificar status
docker-compose ps

# Ver logs
docker-compose logs -f
```

## ✅ Testes

### 1. Verificar Health Check
```powershell
curl http://localhost:5000/health
```

**Resposta esperada:**
```json
{
  "status": "healthy",
  "services": {
    "web": "online",
    "database": "online",
    "cache": "online"
  }
}
```

### 2. Listar Tarefas
```powershell
curl http://localhost:5000/tarefas
```

### 3. Criar Nova Tarefa
```powershell
curl -X POST http://localhost:5000/tarefas `
  -H "Content-Type: application/json" `
  -d '{"titulo": "Nova tarefa", "descricao": "Teste de criação"}'
```

### 4. Verificar Cache (Execute 2x rapidamente)
```powershell
curl http://localhost:5000/stats
# Primeira: fonte = "database"
# Segunda:  fonte = "cache"
```

### 5. Verificar Estatísticas
```powershell
curl http://localhost:5000/stats
```

## 🔄 Fluxo de Dados

```
1. Cliente faz requisição GET /tarefas
   │
2. Flask verifica cache Redis
   │
   ├─► Cache HIT: Retorna dados do Redis
   │
   └─► Cache MISS:
       │
       3. Consulta PostgreSQL
       │
       4. Salva resultado no Redis (TTL: 30s)
       │
       5. Retorna dados ao cliente
```

## 📝 Docker Compose Explicado

```yaml
services:
  web:
    depends_on:
      db:
        condition: service_healthy    # Aguarda DB estar saudável
      cache:
        condition: service_healthy    # Aguarda Cache estar saudável
    networks:
      - desafio3-network              # Rede interna

  db:
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]  # Verificação de saúde
      interval: 5s
      
  cache:
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]  # Verificação de saúde

networks:
  desafio3-network:
    driver: bridge                    # Rede bridge isolada

volumes:
  desafio3-db-data:                   # Dados persistentes do PostgreSQL
  desafio3-cache-data:                # Dados persistentes do Redis
```

## 🔑 Variáveis de Ambiente

| Variável | Serviço | Valor |
|----------|---------|-------|
| `DB_HOST` | web | db |
| `DB_PORT` | web | 5432 |
| `DB_NAME` | web | desafio3 |
| `DB_USER` | web | postgres |
| `DB_PASSWORD` | web | postgres123 |
| `REDIS_HOST` | web | cache |
| `REDIS_PORT` | web | 6379 |
| `POSTGRES_DB` | db | desafio3 |
| `POSTGRES_USER` | db | postgres |
| `POSTGRES_PASSWORD` | db | postgres123 |

## 🧹 Limpeza

```powershell
# Parar serviços
docker-compose down

# Parar e remover volumes
docker-compose down -v

# Remover imagens
docker-compose down --rmi all
```

## 📝 Decisões Técnicas

1. **depends_on com condition**: Garante ordem de inicialização correta
2. **Health checks**: Verifica se serviços estão realmente prontos
3. **Rede bridge dedicada**: Isola comunicação entre serviços
4. **Cache com TTL**: Evita dados desatualizados (30s para listas, 60s para itens)
5. **Volumes nomeados**: Facilita gerenciamento e persistência
6. **Alpine images**: Menor footprint de memória e disco
