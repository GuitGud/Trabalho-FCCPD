# Desafio 1 — Containers em Rede

## 📋 Objetivo

Criar dois containers que se comunicam por uma rede Docker customizada.

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│                    desafio1-network                         │
│                   (Rede Bridge Docker)                      │
│                                                             │
│  ┌─────────────────────┐       ┌─────────────────────┐     │
│  │  desafio1-servidor  │       │  desafio1-cliente   │     │
│  │  ┌───────────────┐  │       │  ┌───────────────┐  │     │
│  │  │    Nginx      │  │ HTTP  │  │    Alpine     │  │     │
│  │  │   (8080)      │◄─┼───────┼──│   + curl      │  │     │
│  │  └───────────────┘  │       │  │   (loop 5s)   │  │     │
│  │                     │       │  └───────────────┘  │     │
│  └─────────────────────┘       └─────────────────────┘     │
│           │                                                 │
└───────────┼─────────────────────────────────────────────────┘
            │
            ▼ Porta 8080 exposta
      ┌───────────┐
      │  Host     │
      │ localhost │
      └───────────┘
```

## 📁 Estrutura de Arquivos

```
desafio1/
├── Dockerfile.server    # Imagem do servidor Nginx
├── Dockerfile.client    # Imagem do cliente com curl
├── index.html           # Página HTML servida
├── client-script.sh     # Script de requisições periódicas
├── run.ps1              # Script de execução (Windows)
└── README.md            # Esta documentação
```

## 🔧 Componentes

### 1. Servidor (Nginx)
- **Imagem base**: `nginx:alpine`
- **Porta**: 8080
- **Função**: Servir página HTML customizada
- **Network alias**: `servidor`

### 2. Cliente (Alpine + curl)
- **Imagem base**: `alpine:latest`
- **Função**: Fazer requisições HTTP a cada 5 segundos
- **Destino**: `http://servidor:8080`

### 3. Rede Docker
- **Nome**: `desafio1-network`
- **Tipo**: Bridge (padrão)
- **Permite**: Comunicação por nome de container

## 🚀 Instruções de Execução

### Pré-requisitos
- Docker instalado e funcionando
- PowerShell (Windows)

### Passo a Passo

1. **Abrir terminal na pasta do desafio**:
```powershell
cd desafio1
```

2. **Executar o script**:
```powershell
.\run.ps1
```

3. **Verificar comunicação** (os logs do cliente serão exibidos automaticamente)

### Comandos Manuais (Alternativa)

```powershell
# Criar rede
docker network create desafio1-network

# Construir imagens
docker build -f Dockerfile.server -t desafio1-servidor .
docker build -f Dockerfile.client -t desafio1-cliente .

# Iniciar servidor
docker run -d --name desafio1-servidor --network desafio1-network --network-alias servidor -p 8080:8080 desafio1-servidor

# Iniciar cliente
docker run -d --name desafio1-cliente --network desafio1-network desafio1-cliente

# Ver logs da comunicação
docker logs -f desafio1-cliente
```

## ✅ Verificação

### 1. Acessar servidor pelo navegador
```
http://localhost:8080
```

### 2. Ver logs do cliente (requisições HTTP)
```powershell
docker logs -f desafio1-cliente
```

**Saída esperada**:
```
=== Cliente Docker - Iniciando requisições ao servidor ===
Alvo: http://servidor:8080

----------------------------------------
[2024-12-07 20:00:00] Requisição #1
----------------------------------------
<!DOCTYPE html>
<html lang="pt-BR">
...
HTTP Status: 200
Tempo: 0.003s
```

### 3. Ver logs do servidor (requisições recebidas)
```powershell
docker logs desafio1-servidor
```

### 4. Inspecionar a rede
```powershell
docker network inspect desafio1-network
```

## 🧹 Limpeza

```powershell
# Parar containers
docker stop desafio1-servidor desafio1-cliente

# Remover containers
docker rm desafio1-servidor desafio1-cliente

# Remover rede
docker network rm desafio1-network

# Remover imagens (opcional)
docker rmi desafio1-servidor desafio1-cliente
```

## 📝 Decisões Técnicas

1. **Nginx Alpine**: Escolhido por ser leve (~5MB) e otimizado para containers
2. **Alpine para cliente**: Imagem mínima com fácil instalação do curl
3. **Network alias**: Permite usar nome `servidor` ao invés de IP dinâmico
4. **Sleep 5s**: Intervalo suficiente para demonstrar comunicação contínua
5. **Porta 8080**: Evita conflitos com serviços locais na porta 80

## 🔍 Explicação do Funcionamento

1. A rede `desafio1-network` é criada como bridge isolada
2. O servidor Nginx é iniciado com alias `servidor` na rede
3. O cliente é iniciado na mesma rede
4. O cliente resolve `servidor` via DNS interno do Docker
5. A cada 5 segundos, o cliente faz GET em `http://servidor:8080`
6. Os logs mostram as requisições HTTP e respostas
