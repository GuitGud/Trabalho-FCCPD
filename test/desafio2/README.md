# Desafio 2 — Volumes e Persistência

## 📋 Objetivo

Demonstrar persistência de dados usando volumes Docker, provando que os dados sobrevivem à remoção do container.

## 🏗️ Arquitetura

```
┌────────────────────────────────────────────────────────────────┐
│                     Docker Host                                 │
│                                                                 │
│  ┌─────────────────────┐       ┌─────────────────────┐        │
│  │    desafio2-db      │       │   desafio2-reader   │        │
│  │  ┌───────────────┐  │       │  ┌───────────────┐  │        │
│  │  │  PostgreSQL   │  │  SQL  │  │    Python     │  │        │
│  │  │    :5432      │◄─┼───────┼──│   + psycopg2  │  │        │
│  │  └───────┬───────┘  │       │  └───────────────┘  │        │
│  │          │          │       │                     │        │
│  └──────────┼──────────┘       └─────────────────────┘        │
│             │                                                  │
│             ▼                                                  │
│  ┌─────────────────────┐                                       │
│  │   desafio2-data     │  ◄── Volume Docker (persistente)     │
│  │  /var/lib/postgres  │                                       │
│  └─────────────────────┘                                       │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## 📁 Estrutura de Arquivos

```
desafio2/
├── docker-compose.yml   # Orquestração dos serviços
├── Dockerfile.reader    # Imagem do leitor Python
├── init.sql             # Script de inicialização do banco
├── reader.py            # Script Python para ler dados
├── run.ps1              # Script de demonstração
└── README.md            # Esta documentação
```

## 🔧 Componentes

### 1. Banco de Dados (PostgreSQL)
- **Imagem**: `postgres:15-alpine`
- **Porta**: 5432
- **Volume**: `desafio2-data` montado em `/var/lib/postgresql/data`
- **Inicialização**: `init.sql` executado automaticamente

### 2. Leitor (Python)
- **Imagem**: `python:3.11-slim`
- **Dependência**: `psycopg2-binary`
- **Função**: Conectar ao banco e exibir dados persistidos

### 3. Volume
- **Nome**: `desafio2-data`
- **Tipo**: Named volume (gerenciado pelo Docker)
- **Persistência**: Mantém dados após remoção do container

## 🚀 Instruções de Execução

### Demonstração Automática (Recomendado)

```powershell
cd desafio2
.\run.ps1
```

O script demonstra automaticamente:
1. Criação do container e população do banco
2. Remoção do container
3. Verificação do volume persistente
4. Recriação do container
5. Leitura dos dados (provando persistência)

### Execução Manual

```powershell
# 1. Subir serviços
docker-compose up -d db
Start-Sleep -Seconds 10

# 2. Ler dados
docker-compose up reader

# 3. Acessar banco diretamente
docker exec -it desafio2-db psql -U postgres -d desafio2

# 4. No psql, executar querys
SELECT * FROM usuarios;
SELECT * FROM produtos;

# 5. Demonstrar persistência
docker-compose down           # Remove containers
docker volume ls              # Volume ainda existe!
docker-compose up -d db       # Recria container
docker-compose up reader      # Dados ainda lá!
```

## ✅ Verificação de Persistência

### Passo 1: Criar e popular banco
```powershell
docker-compose up -d
docker-compose logs reader
```

### Passo 2: Verificar dados iniciais
```
📋 TABELA: USUARIOS
------------------------------------------------------------
ID    Nome                 Email                          Ativo
1     João Silva           joao.silva@email.com           ✅
2     Maria Santos         maria.santos@email.com         ✅
...
Total de usuários: 5
```

### Passo 3: Remover container
```powershell
docker-compose down
docker ps -a  # Nenhum container
docker volume ls  # Volume existe!
```

### Passo 4: Recriar e verificar
```powershell
docker-compose up -d db
docker-compose up reader
# Os mesmos 5 usuários aparecem!
```

## 🧹 Limpeza

```powershell
# Remover containers
docker-compose down

# Remover containers E volumes (dados serão perdidos)
docker-compose down -v

# Verificar remoção
docker volume ls
```

## 📝 Decisões Técnicas

1. **PostgreSQL Alpine**: Versão leve (~80MB) mas completa
2. **Named Volume**: Mais seguro e fácil de gerenciar que bind mounts
3. **Health Check**: Garante que o reader só inicia quando DB está pronto
4. **init.sql**: Script de inicialização padrão do PostgreSQL
5. **psycopg2-binary**: Driver Python pré-compilado (sem dependências de build)

## 🔍 Explicação do Funcionamento

### Volumes Docker

Volumes são o mecanismo preferido para persistir dados em containers:

```yaml
volumes:
  - desafio2-data:/var/lib/postgresql/data
```

- **`desafio2-data`**: Nome do volume (gerenciado pelo Docker)
- **`/var/lib/postgresql/data`**: Diretório de dados do PostgreSQL

### Ciclo de Vida

1. **Primeiro `docker-compose up`**:
   - Docker cria o volume `desafio2-data`
   - PostgreSQL inicializa o banco no volume
   - `init.sql` é executado (cria tabelas e dados)

2. **`docker-compose down`**:
   - Container é removido
   - Volume permanece intacto

3. **Segundo `docker-compose up`**:
   - Novo container é criado
   - Volume existente é montado
   - Dados estão lá!

### Onde ficam os dados?

```powershell
docker volume inspect desafio2-data
```

Saída:
```json
{
    "Name": "desafio2-data",
    "Mountpoint": "/var/lib/docker/volumes/desafio2-data/_data"
}
```

## 📊 Tabelas Criadas

### usuarios
| Coluna | Tipo | Descrição |
|--------|------|-----------|
| id | SERIAL | Chave primária |
| nome | VARCHAR(100) | Nome completo |
| email | VARCHAR(100) | Email único |
| data_cadastro | TIMESTAMP | Data de criação |
| ativo | BOOLEAN | Status do usuário |

### produtos
| Coluna | Tipo | Descrição |
|--------|------|-----------|
| id | SERIAL | Chave primária |
| nome | VARCHAR(200) | Nome do produto |
| preco | DECIMAL(10,2) | Preço em reais |
| estoque | INTEGER | Quantidade em estoque |
| criado_em | TIMESTAMP | Data de criação |
