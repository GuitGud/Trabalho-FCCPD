# Desafio 4 — Microsserviços Independentes

## 📋 Objetivo

Criar dois microsserviços independentes que se comunicam via HTTP.

## 🏗️ Arquitetura

```
┌────────────────────────────────────────────────────────────────────────────┐
│                          desafio4-network                                   │
│                                                                             │
│  ┌─────────────────────────────┐       ┌─────────────────────────────┐    │
│  │      Users Service (A)      │       │   Aggregator Service (B)    │    │
│  │  ┌───────────────────────┐  │       │  ┌───────────────────────┐  │    │
│  │  │        Flask          │  │  HTTP │  │        Flask          │  │    │
│  │  │        :5001          │◄─┼───────┼──│        :5002          │  │    │
│  │  │                       │  │       │  │                       │  │    │
│  │  │  /users               │  │       │  │  /combined            │  │    │
│  │  │  /users/<id>          │  │       │  │  /combined/<id>       │  │    │
│  │  │  /users/ativos        │  │       │  │  /relatorio           │  │    │
│  │  └───────────────────────┘  │       │  └───────────────────────┘  │    │
│  └─────────────────────────────┘       └─────────────────────────────┘    │
│              │                                       │                     │
└──────────────┼───────────────────────────────────────┼─────────────────────┘
               │                                       │
               ▼                                       ▼
          :5001/tcp                               :5002/tcp
     ┌──────────────────────────────────────────────────────┐
     │                    Host Machine                       │
     └──────────────────────────────────────────────────────┘
```

## 📁 Estrutura de Arquivos

```
desafio4/
├── docker-compose.yml          # Orquestração dos microsserviços
├── run.ps1                     # Script de execução
├── README.md                   # Esta documentação
├── users-service/              # Microsserviço A
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
└── aggregator-service/         # Microsserviço B
    ├── Dockerfile
    ├── app.py
    └── requirements.txt
```

## 🔧 Microsserviços

### Microsserviço A: Users Service

| Propriedade | Valor |
|-------------|-------|
| Container | `desafio4-users` |
| Porta | 5001 |
| Função | Fornece dados de usuários |

**Endpoints:**

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Informações do serviço |
| GET | `/health` | Status de saúde |
| GET | `/users` | Lista todos os usuários |
| GET | `/users/<id>` | Retorna usuário específico |
| GET | `/users/ativos` | Lista apenas usuários ativos |

**Exemplo de resposta `/users`:**
```json
{
  "total": 5,
  "usuarios": [
    {
      "id": 1,
      "nome": "João Silva",
      "email": "joao.silva@email.com",
      "cargo": "Desenvolvedor Senior",
      "departamento": "Tecnologia",
      "data_admissao": "2020-03-15",
      "ativo": true
    }
  ]
}
```

### Microsserviço B: Aggregator Service

| Propriedade | Valor |
|-------------|-------|
| Container | `desafio4-aggregator` |
| Porta | 5002 |
| Função | Consome e agrega dados do Users Service |

**Endpoints:**

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Informações do serviço |
| GET | `/health` | Status + dependências |
| GET | `/combined` | Usuários com info combinada |
| GET | `/combined/<id>` | Info combinada de um usuário |
| GET | `/relatorio` | Relatório completo |

**Exemplo de resposta `/combined`:**
```json
{
  "fonte": "users-service",
  "processado_por": "aggregator-service",
  "usuarios": [
    {
      "id": 1,
      "resumo": "João Silva - Desenvolvedor Senior",
      "detalhes": {
        "nome_completo": "João Silva",
        "cargo": "Desenvolvedor Senior",
        "departamento": "Tecnologia",
        "status": "Ativo"
      },
      "tempo_empresa": {
        "tempo_formatado": "4 ano(s) e 8 mês(es)",
        "ativo_desde": "Ativo desde 2020-03-15"
      },
      "mensagem": "Usuário João Silva está ativo e trabalha como Desenvolvedor Senior..."
    }
  ]
}
```

## 🚀 Instruções de Execução

### Execução Rápida
```powershell
cd desafio4
.\run.ps1
```

### Execução Manual
```powershell
# Construir e iniciar
docker-compose up -d --build

# Verificar status
docker-compose ps

# Ver logs
docker-compose logs -f
```

## ✅ Testes de Comunicação

### 1. Testar Users Service (A)
```powershell
# Listar usuários
curl http://localhost:5001/users

# Obter usuário específico
curl http://localhost:5001/users/1
```

### 2. Testar Aggregator Service (B)
```powershell
# Listar usuários combinados
curl http://localhost:5002/combined

# Obter info combinada de um usuário
curl http://localhost:5002/combined/1

# Gerar relatório
curl http://localhost:5002/relatorio
```

### 3. Verificar Health Check
```powershell
curl http://localhost:5002/health
```

**Resposta esperada:**
```json
{
  "status": "healthy",
  "service": "aggregator-service",
  "dependencies": {
    "users-service": "online"
  }
}
```

## 🔄 Fluxo de Comunicação

```
1. Cliente faz requisição para Aggregator (:5002)
   │
2. Aggregator faz requisição HTTP para Users (:5001)
   │
3. Users retorna lista de usuários (JSON)
   │
4. Aggregator processa e adiciona informações:
   - Calcula tempo de empresa
   - Gera resumo
   - Formata mensagem humanizada
   │
5. Aggregator retorna resultado combinado ao cliente
```

## 📝 Decisões Técnicas

1. **Comunicação HTTP**: Protocolo simples e universal
2. **Serviços independentes**: Cada um em seu próprio container
3. **Dockerfiles separados**: Isolamento completo
4. **Health checks**: Verificação de dependências
5. **Variável de ambiente**: URL do serviço configurável

## 🧹 Limpeza

```powershell
# Parar serviços
docker-compose down

# Remover imagens
docker-compose down --rmi all
```

## 🔍 Verificar Comunicação via Logs

```powershell
# Ver logs de ambos os serviços
docker-compose logs -f

# Ver apenas logs do aggregator (onde aparecem as requisições)
docker-compose logs -f aggregator-service
```

Você verá mensagens indicando as requisições HTTP entre os serviços.
