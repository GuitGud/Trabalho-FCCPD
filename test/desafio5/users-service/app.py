from flask import Flask, jsonify
from datetime import datetime

app = Flask(__name__)

# Dados de usuários
USUARIOS = [
    {"id": 1, "nome": "João Silva", "email": "joao@email.com", "tipo": "premium"},
    {"id": 2, "nome": "Maria Santos", "email": "maria@email.com", "tipo": "standard"},
    {"id": 3, "nome": "Pedro Oliveira", "email": "pedro@email.com", "tipo": "premium"},
    {"id": 4, "nome": "Ana Costa", "email": "ana@email.com", "tipo": "standard"},
    {"id": 5, "nome": "Carlos Ferreira", "email": "carlos@email.com", "tipo": "premium"}
]

@app.route('/')
def home():
    return jsonify({
        'servico': 'Users Microservice',
        'versao': '1.0.0',
        'endpoints': ['/health', '/users', '/users/<id>']
    })

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'users-service',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/users')
def listar():
    return jsonify({
        'total': len(USUARIOS),
        'users': USUARIOS
    })

@app.route('/users/<int:id>')
def obter(id):
    user = next((u for u in USUARIOS if u['id'] == id), None)
    if not user:
        return jsonify({'erro': 'Usuário não encontrado'}), 404
    return jsonify(user)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
