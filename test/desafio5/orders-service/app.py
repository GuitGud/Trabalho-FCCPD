from flask import Flask, jsonify
from datetime import datetime, timedelta
import random

app = Flask(__name__)

# Dados de pedidos
PEDIDOS = [
    {"id": 1, "usuario_id": 1, "produto": "Notebook Dell", "valor": 4500.00, "status": "entregue", "data": "2024-11-01"},
    {"id": 2, "usuario_id": 1, "produto": "Mouse Logitech", "valor": 150.00, "status": "entregue", "data": "2024-11-15"},
    {"id": 3, "usuario_id": 2, "produto": "Teclado Mecânico", "valor": 350.00, "status": "enviado", "data": "2024-12-01"},
    {"id": 4, "usuario_id": 3, "produto": "Monitor 27\"", "valor": 1200.00, "status": "processando", "data": "2024-12-05"},
    {"id": 5, "usuario_id": 4, "produto": "Webcam HD", "valor": 200.00, "status": "entregue", "data": "2024-10-20"},
    {"id": 6, "usuario_id": 5, "produto": "Headset Gamer", "valor": 450.00, "status": "enviado", "data": "2024-12-03"},
    {"id": 7, "usuario_id": 1, "produto": "SSD 1TB", "valor": 380.00, "status": "processando", "data": "2024-12-06"}
]

@app.route('/')
def home():
    return jsonify({
        'servico': 'Orders Microservice',
        'versao': '1.0.0',
        'endpoints': ['/health', '/orders', '/orders/<id>', '/orders/user/<user_id>']
    })

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'orders-service',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/orders')
def listar():
    return jsonify({
        'total': len(PEDIDOS),
        'orders': PEDIDOS
    })

@app.route('/orders/<int:id>')
def obter(id):
    pedido = next((p for p in PEDIDOS if p['id'] == id), None)
    if not pedido:
        return jsonify({'erro': 'Pedido não encontrado'}), 404
    return jsonify(pedido)

@app.route('/orders/user/<int:user_id>')
def por_usuario(user_id):
    pedidos = [p for p in PEDIDOS if p['usuario_id'] == user_id]
    return jsonify({
        'usuario_id': user_id,
        'total': len(pedidos),
        'orders': pedidos
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002)
