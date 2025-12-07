from flask import Flask, jsonify
from datetime import datetime, timedelta
import random

app = Flask(__name__)

# Dados de usuários (simulando banco de dados)
USUARIOS = [
    {
        "id": 1,
        "nome": "João Silva",
        "email": "joao.silva@email.com",
        "cargo": "Desenvolvedor Senior",
        "departamento": "Tecnologia",
        "data_admissao": "2020-03-15",
        "ativo": True
    },
    {
        "id": 2,
        "nome": "Maria Santos",
        "email": "maria.santos@email.com",
        "cargo": "Product Manager",
        "departamento": "Produto",
        "data_admissao": "2019-07-22",
        "ativo": True
    },
    {
        "id": 3,
        "nome": "Pedro Oliveira",
        "email": "pedro.oliveira@email.com",
        "cargo": "DevOps Engineer",
        "departamento": "Infraestrutura",
        "data_admissao": "2021-01-10",
        "ativo": True
    },
    {
        "id": 4,
        "nome": "Ana Costa",
        "email": "ana.costa@email.com",
        "cargo": "UX Designer",
        "departamento": "Design",
        "data_admissao": "2022-05-03",
        "ativo": True
    },
    {
        "id": 5,
        "nome": "Carlos Ferreira",
        "email": "carlos.ferreira@email.com",
        "cargo": "Data Analyst",
        "departamento": "Dados",
        "data_admissao": "2018-11-28",
        "ativo": False
    }
]

@app.route('/')
def home():
    return jsonify({
        'servico': 'Users Service',
        'versao': '1.0.0',
        'descricao': 'Microsserviço A - Fornece dados de usuários',
        'endpoints': {
            '/': 'Informações do serviço',
            '/health': 'Status do serviço',
            '/users': 'Lista todos os usuários',
            '/users/<id>': 'Retorna usuário específico'
        }
    })

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'users-service',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/users')
def listar_usuarios():
    return jsonify({
        'total': len(USUARIOS),
        'usuarios': USUARIOS
    })

@app.route('/users/<int:user_id>')
def obter_usuario(user_id):
    usuario = next((u for u in USUARIOS if u['id'] == user_id), None)
    
    if not usuario:
        return jsonify({'erro': 'Usuário não encontrado'}), 404
    
    return jsonify(usuario)

@app.route('/users/ativos')
def usuarios_ativos():
    ativos = [u for u in USUARIOS if u['ativo']]
    return jsonify({
        'total': len(ativos),
        'usuarios': ativos
    })

if __name__ == '__main__':
    print("=" * 50)
    print("  USERS SERVICE - Microsserviço A")
    print("  Porta: 5001")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5001, debug=True)
