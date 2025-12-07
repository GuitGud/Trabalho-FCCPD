#!/bin/sh

echo "=== Cliente Docker - Iniciando requisições ao servidor ==="
echo "Alvo: http://servidor:8080"
echo ""

contador=1
while true; do
    echo "----------------------------------------"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Requisição #$contador"
    echo "----------------------------------------"
    
    # Fazer requisição HTTP e mostrar resposta
    resposta=$(curl -s -w "\nHTTP Status: %{http_code}\nTempo: %{time_total}s" http://servidor:8080)
    
    echo "$resposta"
    echo ""
    
    contador=$((contador + 1))
    
    # Aguardar 5 segundos antes da próxima requisição
    sleep 5
done
