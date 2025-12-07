# Script de execução - Desafio 5: API Gateway
# PowerShell Script para Windows

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Desafio 5 - API Gateway" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Limpar recursos anteriores
Write-Host "[1/4] Limpando recursos anteriores..." -ForegroundColor Yellow
docker-compose down 2>$null

# 2. Construir e iniciar serviços
Write-Host "[2/4] Construindo e iniciando serviços..." -ForegroundColor Yellow
docker-compose up -d --build

# 3. Aguardar serviços
Write-Host "[3/4] Aguardando serviços iniciarem..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# 4. Verificar status
Write-Host "[4/4] Testando API Gateway..." -ForegroundColor Yellow
Write-Host ""

Write-Host "=== Containers Ativos ===" -ForegroundColor Cyan
docker-compose ps
Write-Host ""

Write-Host "=== Health Check do Gateway ===" -ForegroundColor Cyan
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8080/health" -Method Get
    Write-Host "  Status: $($health.status)" -ForegroundColor $(if ($health.status -eq 'healthy') { 'Green' }else { 'Yellow' })
    Write-Host "  Gateway:        $($health.services.gateway)" -ForegroundColor Green
    Write-Host "  Users-Service:  $($health.services.'users-service')" -ForegroundColor $(if ($health.services.'users-service' -eq 'online') { 'Green' }else { 'Red' })
    Write-Host "  Orders-Service: $($health.services.'orders-service')" -ForegroundColor $(if ($health.services.'orders-service' -eq 'online') { 'Green' }else { 'Red' })
}
catch {
    Write-Host "  Erro ao verificar health" -ForegroundColor Red
}
Write-Host ""

Write-Host "=== Teste /users via Gateway ===" -ForegroundColor Cyan
try {
    $users = Invoke-RestMethod -Uri "http://localhost:8080/users" -Method Get
    Write-Host "  Total de usuários: $($users.total)" -ForegroundColor Green
}
catch {
    Write-Host "  Erro" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== Teste /orders via Gateway ===" -ForegroundColor Cyan
try {
    $orders = Invoke-RestMethod -Uri "http://localhost:8080/orders" -Method Get
    Write-Host "  Total de pedidos: $($orders.total)" -ForegroundColor Green
}
catch {
    Write-Host "  Erro" -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  API Gateway funcionando!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Endpoints via Gateway (http://localhost:8080):" -ForegroundColor Cyan
Write-Host "  /health              Health check" -ForegroundColor White
Write-Host "  /users               Lista usuários" -ForegroundColor White
Write-Host "  /users/<id>          Usuário específico" -ForegroundColor White
Write-Host "  /orders              Lista pedidos" -ForegroundColor White
Write-Host "  /orders/<id>         Pedido específico" -ForegroundColor White
Write-Host "  /users/<id>/orders   Pedidos de um usuário" -ForegroundColor White
Write-Host "  /dashboard           Visão consolidada" -ForegroundColor White
Write-Host ""
Write-Host "Comandos úteis:" -ForegroundColor Cyan
Write-Host "  Ver logs:    docker-compose logs -f" -ForegroundColor White
Write-Host "  Parar:       docker-compose down" -ForegroundColor White
