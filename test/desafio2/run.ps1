# Script de demonstração de persistência - Desafio 2
# PowerShell Script para Windows

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Desafio 2 - Volumes e Persistência" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Fase 1: Criar e popular o banco
Write-Host "=== FASE 1: Criar container e banco de dados ===" -ForegroundColor Yellow
Write-Host ""

Write-Host "[1.1] Iniciando container PostgreSQL com volume..." -ForegroundColor White
docker-compose up -d db
Write-Host "Aguardando banco inicializar..." -ForegroundColor Gray
Start-Sleep -Seconds 10

Write-Host "[1.2] Verificando dados no banco..." -ForegroundColor White
docker-compose up reader
Write-Host ""

# Fase 2: Remover container
Write-Host "=== FASE 2: Remover container (simular falha) ===" -ForegroundColor Yellow
Write-Host ""

Write-Host "[2.1] Parando e removendo container do banco..." -ForegroundColor White
docker-compose down

Write-Host "[2.2] Verificando que o container foi removido..." -ForegroundColor White
docker ps -a --filter "name=desafio2"
Write-Host ""

Write-Host "[2.3] Verificando que o volume ainda existe..." -ForegroundColor White
docker volume ls --filter "name=desafio2-data"
Write-Host ""

# Fase 3: Recriar container e verificar dados
Write-Host "=== FASE 3: Recriar container e verificar persistência ===" -ForegroundColor Yellow
Write-Host ""

Write-Host "[3.1] Recriando container PostgreSQL..." -ForegroundColor White
docker-compose up -d db
Write-Host "Aguardando banco reiniciar..." -ForegroundColor Gray
Start-Sleep -Seconds 8

Write-Host "[3.2] Lendo dados persistidos..." -ForegroundColor White
docker-compose up reader
Write-Host ""

Write-Host "========================================" -ForegroundColor Green
Write-Host "  DEMONSTRAÇÃO CONCLUÍDA!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Os dados foram mantidos mesmo após remover o container!" -ForegroundColor Green
Write-Host "Isso demonstra a persistência através de volumes Docker." -ForegroundColor White
Write-Host ""
Write-Host "Comandos úteis:" -ForegroundColor Cyan
Write-Host "  Acessar banco:     docker exec -it desafio2-db psql -U postgres -d desafio2" -ForegroundColor White
Write-Host "  Listar volumes:    docker volume ls" -ForegroundColor White
Write-Host "  Remover volume:    docker volume rm desafio2-data" -ForegroundColor White
Write-Host "  Limpar tudo:       docker-compose down -v" -ForegroundColor White
