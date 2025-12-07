from flask import Flask, jsonify
from datetime import datetime, timedelta
import requests
import os

app = Flask(__name__)

# URL do serviço de usuários
USERS_SERVICE_URL = os.getenv('USERS_SERVICE_URL', 'http://users-service:5001')

def calcular_tempo_empresa(data_admissao):
    """Calcula tempo de empresa baseado na data de admissão"""
    admissao = datetime.strptime(data_admissao, '%Y-%m-%d')
    hoje = datetime.now()
    diferenca = hoje - admissao
    
    anos = diferenca.days // 365
    meses = (diferenca.days % 365) // 30
    
    if anos > 0:
        return f"{anos} ano(s) e {meses} mês(es)"
    else:
        return f"{meses} mês(es)"

def gerar_status_detalhado(usuario):
    """Gera informações detalhadas combinadas do usuário"""
    tempo_empresa = calcular_tempo_empresa(usuario['data_admissao'])
    
    return {
        'id': usuario['id'],
        'resumo': f"{usuario['nome']} - {usuario['cargo']}",
        'detalhes': {
            'nome_completo': usuario['nome'],
            'email': usuario['email'],
            'cargo': usuario['cargo'],
            'departamento': usuario['departamento'],
            'status': 'Ativo' if usuario['ativo'] else 'Inativo'
        },
        'tempo_empresa': {
            'data_admissao': usuario['data_admissao'],
            'tempo_formatado': tempo_empresa,
            'ativo_desde': f"Ativo desde {usuario['data_admissao']}" if usuario['ativo'] else f"Inativo (admitido em {usuario['data_admissao']})"
        },
        'mensagem': f"Usuário {usuario['nome']} está {'ativo' if usuario['ativo'] else 'inativo'} e trabalha como {usuario['cargo']} no departamento de {usuario['departamento']} há {tempo_empresa}."
    }

@app.route('/')
def home():
    return jsonify({
        'servico': 'Aggregator Service',
        'versao': '1.0.0',
        'descricao': 'Microsserviço B - Consome Users Service e agrega informações',
        'endpoints': {
            '/': 'Informações do serviço',
            '/health': 'Status do serviço',
            '/combined': 'Lista usuários com informações combinadas',
            '/combined/<id>': 'Informações combinadas de um usuário',
            '/relatorio': 'Relatório completo de todos os usuários'
        }
    })

@app.route('/health')
def health():
    # Verificar conexão com users-service
    users_status = 'offline'
    try:
        response = requests.get(f'{USERS_SERVICE_URL}/health', timeout=5)
        if response.status_code == 200:
            users_status = 'online'
    except:
        pass
    
    return jsonify({
        'status': 'healthy' if users_status == 'online' else 'degraded',
        'service': 'aggregator-service',
        'dependencies': {
            'users-service': users_status
        },
        'timestamp': datetime.now().isoformat()
    })

@app.route('/combined')
def listar_combinados():
    try:
        # Buscar usuários do microsserviço A
        response = requests.get(f'{USERS_SERVICE_URL}/users', timeout=10)
        response.raise_for_status()
        
        dados = response.json()
        usuarios = dados.get('usuarios', [])
        
        # Processar e agregar informações
        usuarios_combinados = []
        for usuario in usuarios:
            info_combinada = gerar_status_detalhado(usuario)
            usuarios_combinados.append(info_combinada)
        
        return jsonify({
            'fonte': 'users-service',
            'processado_por': 'aggregator-service',
            'timestamp': datetime.now().isoformat(),
            'total': len(usuarios_combinados),
            'usuarios': usuarios_combinados
        })
        
    except requests.RequestException as e:
        return jsonify({
            'erro': 'Não foi possível conectar ao serviço de usuários',
            'detalhes': str(e)
        }), 503

@app.route('/combined/<int:user_id>')
def obter_combinado(user_id):
    try:
        # Buscar usuário específico
        response = requests.get(f'{USERS_SERVICE_URL}/users/{user_id}', timeout=10)
        
        if response.status_code == 404:
            return jsonify({'erro': 'Usuário não encontrado'}), 404
        
        response.raise_for_status()
        usuario = response.json()
        
        # Gerar informações combinadas
        info_combinada = gerar_status_detalhado(usuario)
        info_combinada['fonte'] = 'users-service'
        info_combinada['processado_por'] = 'aggregator-service'
        
        return jsonify(info_combinada)
        
    except requests.RequestException as e:
        return jsonify({
            'erro': 'Não foi possível conectar ao serviço de usuários',
            'detalhes': str(e)
        }), 503

@app.route('/relatorio')
def relatorio():
    try:
        response = requests.get(f'{USERS_SERVICE_URL}/users', timeout=10)
        response.raise_for_status()
        
        dados = response.json()
        usuarios = dados.get('usuarios', [])
        
        # Estatísticas
        total = len(usuarios)
        ativos = sum(1 for u in usuarios if u['ativo'])
        inativos = total - ativos
        
        # Usuários por departamento
        departamentos = {}
        for u in usuarios:
            dept = u['departamento']
            if dept not in departamentos:
                departamentos[dept] = 0
            departamentos[dept] += 1
        
        # Gerar relatório
        relatorio = {
            'titulo': 'Relatório de Colaboradores',
            'gerado_em': datetime.now().isoformat(),
            'estatisticas': {
                'total_colaboradores': total,
                'ativos': ativos,
                'inativos': inativos,
                'percentual_ativos': round((ativos / total * 100) if total > 0 else 0, 2)
            },
            'por_departamento': departamentos,
            'detalhes': []
        }
        
        for usuario in usuarios:
            relatorio['detalhes'].append({
                'nome': usuario['nome'],
                'cargo': usuario['cargo'],
                'departamento': usuario['departamento'],
                'status': 'Ativo' if usuario['ativo'] else 'Inativo',
                'tempo_empresa': calcular_tempo_empresa(usuario['data_admissao'])
            })
        
        return jsonify(relatorio)
        
    except requests.RequestException as e:
        return jsonify({
            'erro': 'Não foi possível gerar o relatório',
            'detalhes': str(e)
        }), 503

if __name__ == '__main__':
    print("=" * 50)
    print("  AGGREGATOR SERVICE - Microsserviço B")
    print(f"  Conectando a: {USERS_SERVICE_URL}")
    print("  Porta: 5002")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5002, debug=True)
