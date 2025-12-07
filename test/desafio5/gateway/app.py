from flask import Flask, jsonify, request
from datetime import datetime
import requests
import os

app = Flask(__name__)

# URLs dos microsserviços
USERS_URL = os.getenv('USERS_SERVICE_URL', 'http://users-service:5001')
ORDERS_URL = os.getenv('ORDERS_SERVICE_URL', 'http://orders-service:5002')

@app.route('/')
def home():
    return jsonify({
        'servico': 'API Gateway',
        'versao': '1.0.0',
        'descricao': 'Ponto único de entrada para os microsserviços',
        'endpoints': {
            '/health': 'Status do gateway e serviços',
            '/users': 'Proxy para Users Service',
            '/users/<id>': 'Usuário específico',
            '/orders': 'Proxy para Orders Service',
            '/orders/<id>': 'Pedido específico',
            '/users/<id>/orders': 'Pedidos de um usuário',
            '/dashboard': 'Visão consolidada (usuários + pedidos)'
        }
    })

@app.route('/health')
def health():
    services = {
        'gateway': 'online',
        'users-service': 'offline',
        'orders-service': 'offline'
    }
    
    # Verificar Users Service
    try:
        r = requests.get(f'{USERS_URL}/health', timeout=3)
        if r.status_code == 200:
            services['users-service'] = 'online'
    except:
        pass
    
    # Verificar Orders Service
    try:
        r = requests.get(f'{ORDERS_URL}/health', timeout=3)
        if r.status_code == 200:
            services['orders-service'] = 'online'
    except:
        pass
    
    all_online = all(s == 'online' for s in services.values())
    
    return jsonify({
        'status': 'healthy' if all_online else 'degraded',
        'services': services,
        'timestamp': datetime.now().isoformat()
    })

# ========== PROXY PARA USERS ==========

@app.route('/users')
def get_users():
    try:
        r = requests.get(f'{USERS_URL}/users', timeout=10)
        return jsonify(r.json()), r.status_code
    except requests.RequestException as e:
        return jsonify({'erro': 'Users service unavailable', 'detalhes': str(e)}), 503

@app.route('/users/<int:id>')
def get_user(id):
    try:
        r = requests.get(f'{USERS_URL}/users/{id}', timeout=10)
        return jsonify(r.json()), r.status_code
    except requests.RequestException as e:
        return jsonify({'erro': 'Users service unavailable', 'detalhes': str(e)}), 503

# ========== PROXY PARA ORDERS ==========

@app.route('/orders')
def get_orders():
    try:
        r = requests.get(f'{ORDERS_URL}/orders', timeout=10)
        return jsonify(r.json()), r.status_code
    except requests.RequestException as e:
        return jsonify({'erro': 'Orders service unavailable', 'detalhes': str(e)}), 503

@app.route('/orders/<int:id>')
def get_order(id):
    try:
        r = requests.get(f'{ORDERS_URL}/orders/{id}', timeout=10)
        return jsonify(r.json()), r.status_code
    except requests.RequestException as e:
        return jsonify({'erro': 'Orders service unavailable', 'detalhes': str(e)}), 503

# ========== ORQUESTRAÇÃO ==========

@app.route('/users/<int:user_id>/orders')
def get_user_orders(user_id):
    """Combina dados do usuário com seus pedidos"""
    try:
        # Buscar usuário
        user_resp = requests.get(f'{USERS_URL}/users/{user_id}', timeout=10)
        if user_resp.status_code == 404:
            return jsonify({'erro': 'Usuário não encontrado'}), 404
        user = user_resp.json()
        
        # Buscar pedidos do usuário
        orders_resp = requests.get(f'{ORDERS_URL}/orders/user/{user_id}', timeout=10)
        orders_data = orders_resp.json()
        
        # Combinar dados
        return jsonify({
            'usuario': user,
            'pedidos': orders_data.get('orders', []),
            'total_pedidos': orders_data.get('total', 0),
            'valor_total': sum(p['valor'] for p in orders_data.get('orders', []))
        })
        
    except requests.RequestException as e:
        return jsonify({'erro': 'Service unavailable', 'detalhes': str(e)}), 503

@app.route('/dashboard')
def dashboard():
    """Visão consolidada de todos os dados"""
    try:
        # Buscar todos os usuários
        users_resp = requests.get(f'{USERS_URL}/users', timeout=10)
        users_data = users_resp.json()
        
        # Buscar todos os pedidos
        orders_resp = requests.get(f'{ORDERS_URL}/orders', timeout=10)
        orders_data = orders_resp.json()
        
        # Calcular estatísticas
        orders = orders_data.get('orders', [])
        valor_total = sum(o['valor'] for o in orders)
        
        # Pedidos por status
        por_status = {}
        for o in orders:
            status = o['status']
            if status not in por_status:
                por_status[status] = 0
            por_status[status] += 1
        
        return jsonify({
            'timestamp': datetime.now().isoformat(),
            'resumo': {
                'total_usuarios': users_data.get('total', 0),
                'total_pedidos': orders_data.get('total', 0),
                'valor_total_pedidos': valor_total
            },
            'pedidos_por_status': por_status,
            'usuarios': users_data.get('users', []),
            'ultimos_pedidos': orders[:5]
        })
        
    except requests.RequestException as e:
        return jsonify({'erro': 'Service unavailable', 'detalhes': str(e)}), 503

if __name__ == '__main__':
    print("=" * 50)
    print("  API GATEWAY")
    print(f"  Users Service: {USERS_URL}")
    print(f"  Orders Service: {ORDERS_URL}")
    print("  Porta: 8080")
    print("=" * 50)
    app.run(host='0.0.0.0', port=8080)
