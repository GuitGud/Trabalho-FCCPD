# Script de execução - Desafio 1: Containers em Rede
# PowerShell Script para Windows

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Desafio 1 - Containers em Rede Docker" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Limpar containers e rede anteriores (se existirem)
Write-Host "[1/5] Limpando recursos anteriores..." -ForegroundColor Yellow
docker stop desafio1-servidor desafio1-cliente 2>$null
docker rm desafio1-servidor desafio1-cliente 2>$null
docker network rm desafio1-network 2>$null

# 2. Criar rede Docker customizada
Write-Host "[2/5] Criando rede Docker 'desafio1-network'..." -ForegroundColor Yellow
docker network create desafio1-network
Write-Host "    Rede criada com sucesso!" -ForegroundColor Green

# 3. Construir imagens
Write-Host "[3/5] Construindo imagens Docker..." -ForegroundColor Yellow
docker build -f Dockerfile.server -t desafio1-servidor .
docker build -f Dockerfile.client -t desafio1-cliente .
Write-Host "    Imagens construídas com sucesso!" -ForegroundColor Green

# 4. Iniciar containers na rede customizada
Write-Host "[4/5] Iniciando containers..." -ForegroundColor Yellow

# Servidor Nginx
docker run -d `
    --name desafio1-servidor `
    --network desafio1-network `
    --network-alias servidor `
    -p 8080:8080 `
    desafio1-servidor

Write-Host "    Servidor iniciado na porta 8080" -ForegroundColor Green

# Cliente curl
docker run -d `
    --name desafio1-cliente `
    --network desafio1-network `
    desafio1-cliente

Write-Host "    Cliente iniciado" -ForegroundColor Green

# 5. Mostrar status
Write-Host ""
Write-Host "[5/5] Status dos containers:" -ForegroundColor Yellow
docker ps --filter "name=desafio1"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Comandos úteis:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Ver logs do servidor: docker logs desafio1-servidor" -ForegroundColor White
Write-Host "  Ver logs do cliente:  docker logs -f desafio1-cliente" -ForegroundColor White
Write-Host "  Acessar no navegador: http://localhost:8080" -ForegroundColor White
Write-Host "  Parar containers:     docker stop desafio1-servidor desafio1-cliente" -ForegroundColor White
Write-Host ""
Write-Host "Pressione qualquer tecla para ver os logs do cliente..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Write-Host ""
Write-Host "=== Logs do Cliente (Ctrl+C para sair) ===" -ForegroundColor Cyan
docker logs -f desafio1-cliente
