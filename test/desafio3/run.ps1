# Script de execução - Desafio 3: Docker Compose
# PowerShell Script para Windows

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Desafio 3 - Docker Compose" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Verificar se já existem containers
Write-Host "[1/4] Limpando recursos anteriores..." -ForegroundColor Yellow
docker-compose down 2>$null

# 2. Construir e iniciar serviços
Write-Host "[2/4] Construindo e iniciando serviços..." -ForegroundColor Yellow
docker-compose up -d --build

# 3. Aguardar serviços ficarem prontos
Write-Host "[3/4] Aguardando serviços iniciarem..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# 4. Verificar status
Write-Host "[4/4] Verificando status dos serviços..." -ForegroundColor Yellow
Write-Host ""

# Health check
Write-Host "=== Health Check ===" -ForegroundColor Cyan
$health = Invoke-RestMethod -Uri "http://localhost:5000/health" -Method Get -ErrorAction SilentlyContinue
if ($health) {
    Write-Host "Status: $($health.status)" -ForegroundColor $(if ($health.status -eq 'healthy') { 'Green' }else { 'Yellow' })
    Write-Host "  Web:      $($health.services.web)" -ForegroundColor Green
    Write-Host "  Database: $($health.services.database)" -ForegroundColor $(if ($health.services.database -eq 'online') { 'Green' }else { 'Red' })
    Write-Host "  Cache:    $($health.services.cache)" -ForegroundColor $(if ($health.services.cache -eq 'online') { 'Green' }else { 'Red' })
}
else {
    Write-Host "Erro ao verificar health check" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== Containers Ativos ===" -ForegroundColor Cyan
docker-compose ps

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Serviços iniciados com sucesso!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Endpoints disponíveis:" -ForegroundColor Cyan
Write-Host "  API:      http://localhost:5000" -ForegroundColor White
Write-Host "  Health:   http://localhost:5000/health" -ForegroundColor White
Write-Host "  Tarefas:  http://localhost:5000/tarefas" -ForegroundColor White
Write-Host "  Stats:    http://localhost:5000/stats" -ForegroundColor White
Write-Host ""
Write-Host "Comandos úteis:" -ForegroundColor Cyan
Write-Host "  Ver logs:          docker-compose logs -f" -ForegroundColor White
Write-Host "  Logs do web:       docker-compose logs -f web" -ForegroundColor White
Write-Host "  Parar serviços:    docker-compose down" -ForegroundColor White
Write-Host "  Reiniciar:         docker-compose restart" -ForegroundColor White
Write-Host ""
Write-Host "Testes com curl:" -ForegroundColor Cyan
Write-Host '  curl http://localhost:5000/health' -ForegroundColor Gray
Write-Host '  curl http://localhost:5000/tarefas' -ForegroundColor Gray
Write-Host '  curl http://localhost:5000/stats' -ForegroundColor Gray
