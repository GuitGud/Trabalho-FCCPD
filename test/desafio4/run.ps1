# Script de execução - Desafio 4: Microsserviços Independentes
# PowerShell Script para Windows

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Desafio 4 - Microsserviços" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Limpar recursos anteriores
Write-Host "[1/4] Limpando recursos anteriores..." -ForegroundColor Yellow
docker-compose down 2>$null

# 2. Construir e iniciar serviços
Write-Host "[2/4] Construindo e iniciando microsserviços..." -ForegroundColor Yellow
docker-compose up -d --build

# 3. Aguardar serviços ficarem prontos
Write-Host "[3/4] Aguardando serviços iniciarem..." -ForegroundColor Yellow
Start-Sleep -Seconds 8

# 4. Verificar status
Write-Host "[4/4] Testando comunicação entre microsserviços..." -ForegroundColor Yellow
Write-Host ""

Write-Host "=== Status dos Containers ===" -ForegroundColor Cyan
docker-compose ps
Write-Host ""

Write-Host "=== Teste Microsserviço A (Users) ===" -ForegroundColor Cyan
try {
    $users = Invoke-RestMethod -Uri "http://localhost:5001/users" -Method Get
    Write-Host "  Endpoint: http://localhost:5001/users" -ForegroundColor White
    Write-Host "  Total de usuários: $($users.total)" -ForegroundColor Green
}
catch {
    Write-Host "  Erro ao conectar ao Users Service" -ForegroundColor Red
}
Write-Host ""

Write-Host "=== Teste Microsserviço B (Aggregator) ===" -ForegroundColor Cyan
try {
    $combined = Invoke-RestMethod -Uri "http://localhost:5002/combined" -Method Get
    Write-Host "  Endpoint: http://localhost:5002/combined" -ForegroundColor White
    Write-Host "  Fonte: $($combined.fonte)" -ForegroundColor Green
    Write-Host "  Processado por: $($combined.processado_por)" -ForegroundColor Green
    Write-Host "  Total processados: $($combined.total)" -ForegroundColor Green
}
catch {
    Write-Host "  Erro ao conectar ao Aggregator Service" -ForegroundColor Red
}
Write-Host ""

Write-Host "=== Health Check do Aggregator ===" -ForegroundColor Cyan
try {
    $health = Invoke-RestMethod -Uri "http://localhost:5002/health" -Method Get
    Write-Host "  Status: $($health.status)" -ForegroundColor $(if ($health.status -eq 'healthy') { 'Green' }else { 'Yellow' })
    Write-Host "  Users-Service: $($health.dependencies.'users-service')" -ForegroundColor $(if ($health.dependencies.'users-service' -eq 'online') { 'Green' }else { 'Red' })
}
catch {
    Write-Host "  Erro ao verificar health" -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Microsserviços iniciados!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Endpoints disponíveis:" -ForegroundColor Cyan
Write-Host "  Users Service:      http://localhost:5001" -ForegroundColor White
Write-Host "    /users            Lista de usuários" -ForegroundColor Gray
Write-Host "    /users/<id>       Usuário específico" -ForegroundColor Gray
Write-Host ""
Write-Host "  Aggregator Service: http://localhost:5002" -ForegroundColor White
Write-Host "    /combined         Usuários com info combinada" -ForegroundColor Gray
Write-Host "    /combined/<id>    Info combinada de um usuário" -ForegroundColor Gray
Write-Host "    /relatorio        Relatório completo" -ForegroundColor Gray
Write-Host ""
Write-Host "Comandos úteis:" -ForegroundColor Cyan
Write-Host "  Ver logs:    docker-compose logs -f" -ForegroundColor White
Write-Host "  Parar:       docker-compose down" -ForegroundColor White
