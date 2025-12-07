# Desafio 5 — Microsserviços com API Gateway

## 📋 Objetivo

Criar uma arquitetura com API Gateway centralizando o acesso a dois microsserviços.

## 🏗️ Arquitetura

```
                                    ┌─────────────────────────────────────────────────────────┐
                                    │                   desafio5-network                       │
                                    │                                                          │
┌────────────────┐                  │  ┌─────────────────────────────────────────────────┐   │
│    Cliente     │                  │  │              API Gateway (:8080)                 │   │
│  (navegador/   │      HTTP        │  │  ┌─────────────────────────────────────────┐    │   │
│    curl)       │─────────────────────│  │  Endpoints expostos:                     │    │   │
│                │     :8080        │  │  │  /users   → proxy → users-service       │    │   │
└────────────────┘                  │  │  │  /orders  → proxy → orders-service      │    │   │
                                    │  │  │  /users/<id>/orders → orquestração      │    │   │
                                    │  │  │  /dashboard → agregação                  │    │   │
                                    │  │  └──────────────────┬──────────────────────┘    │   │
                                    │  └─────────────────────┼────────────────────────────┘   │
                                    │                        │                                │
                                    │          ┌─────────────┴─────────────┐                 │
                                    │          │                           │                 │
                                    │          ▼                           ▼                 │
                                    │  ┌───────────────────┐    ┌───────────────────┐       │
                                    │  │  Users Service    │    │  Orders Service   │       │
                                    │  │     (:5001)       │    │     (:5002)       │       │
                                    │  │                   │    │                   │       │
                                    │  │  /users           │    │  /orders          │       │
                                    │  │  /users/<id>      │    │  /orders/<id>     │       │
                                    │  │                   │    │  /orders/user/<id>│       │
                                    │  └───────────────────┘    └───────────────────┘       │
                                    │         ▲                         ▲                   │
                                    │         │    Portas NÃO expostas externamente          │
                                    │         └─────────────────────────┘                   │
                                    └────────────────────────────────────────────────────────┘
```

## 📁 Estrutura de Arquivos

```
desafio5/
├── docker-compose.yml      # Orquestração dos 3 serviços
├── run.ps1                 # Script de execução
├── README.md               # Esta documentação
├── gateway/                # API Gateway
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
├── users-service/          # Microsserviço de Usuários
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
└── orders-service/         # Microsserviço de Pedidos
    ├── Dockerfile
    ├── app.py
    └── requirements.txt
```

## 🔧 Serviços

### API Gateway (Ponto Único de Entrada)

| Propriedade | Valor |
|-------------|-------|
| Container | `desafio5-gateway` |
| Porta | **8080** (única porta exposta) |
| Função | Roteamento e orquestração |

**Endpoints:**

| Endpoint | Tipo | Descrição |
|----------|------|-----------|
| `/` | Info | Informações do gateway |
| `/health` | Status | Health check de todos os serviços |
| `/users` | Proxy | Redireciona para users-service |
| `/users/<id>` | Proxy | Usuário específico |
| `/orders` | Proxy | Redireciona para orders-service |
| `/orders/<id>` | Proxy | Pedido específico |
| `/users/<id>/orders` | Orquestração | Combina usuário + pedidos |
| `/dashboard` | Agregação | Visão consolidada |

### Users Service (Interno)

| Propriedade | Valor |
|-------------|-------|
| Container | `desafio5-users` |
| Porta | 5001 (apenas interna) |
| Função | Fornece dados de usuários |

### Orders Service (Interno)

| Propriedade | Valor |
|-------------|-------|
| Container | `desafio5-orders` |
| Porta | 5002 (apenas interna) |
| Função | Fornece dados de pedidos |

## 🚀 Instruções de Execução

### Execução Rápida
```powershell
cd desafio5
.\run.ps1
```

### Execução Manual
```powershell
docker-compose up -d --build
docker-compose ps
```

## ✅ Testes via API Gateway

### 1. Health Check
```powershell
curl http://localhost:8080/health
```

**Resposta:**
```json
{
  "status": "healthy",
  "services": {
    "gateway": "online",
    "users-service": "online",
    "orders-service": "online"
  }
}
```

### 2. Listar Usuários
```powershell
curl http://localhost:8080/users
```

### 3. Listar Pedidos
```powershell
curl http://localhost:8080/orders
```

### 4. Obter Pedidos de um Usuário (Orquestração)
```powershell
curl http://localhost:8080/users/1/orders
```

**Resposta:**
```json
{
  "usuario": {
    "id": 1,
    "nome": "João Silva",
    "email": "joao@email.com",
    "tipo": "premium"
  },
  "pedidos": [...],
  "total_pedidos": 3,
  "valor_total": 5030.00
}
```

### 5. Dashboard Consolidado
```powershell
curl http://localhost:8080/dashboard
```

## 🔄 Fluxo do Gateway

```
1. Cliente faz requisição para Gateway (:8080)
   │
   ├─► /users ou /orders (Proxy Simples)
   │   └── Gateway repassa para serviço correspondente
   │
   ├─► /users/<id>/orders (Orquestração)
   │   ├── Gateway busca usuário no users-service
   │   ├── Gateway busca pedidos no orders-service
   │   └── Gateway combina e retorna resultado
   │
   └─► /dashboard (Agregação)
       ├── Gateway busca todos os usuários
       ├── Gateway busca todos os pedidos
       ├── Gateway calcula estatísticas
       └── Gateway retorna visão consolidada
```

## 📝 Vantagens do API Gateway

1. **Ponto único de entrada**: Clientes só precisam conhecer uma URL
2. **Segurança**: Microsserviços não são expostos publicamente
3. **Orquestração**: Combina dados de múltiplos serviços
4. **Monitoramento**: Health check centralizado
5. **Escalabilidade**: Serviços podem escalar independentemente

## 🔑 Variáveis de Ambiente

| Variável | Serviço | Valor |
|----------|---------|-------|
| `USERS_SERVICE_URL` | gateway | http://users-service:5001 |
| `ORDERS_SERVICE_URL` | gateway | http://orders-service:5002 |

## 🧹 Limpeza

```powershell
docker-compose down
docker-compose down --rmi all
```

## 📊 Dados de Exemplo

### Usuários
| ID | Nome | Tipo |
|----|------|------|
| 1 | João Silva | premium |
| 2 | Maria Santos | standard |
| 3 | Pedro Oliveira | premium |

### Pedidos
| ID | Usuário | Produto | Valor | Status |
|----|---------|---------|-------|--------|
| 1 | 1 | Notebook Dell | R$ 4.500 | entregue |
| 2 | 1 | Mouse Logitech | R$ 150 | entregue |
| 3 | 2 | Teclado Mecânico | R$ 350 | enviado |
