from flask import Flask, jsonify, request
import psycopg2
import redis
import os
import json
import time

app = Flask(__name__)

# Configurações
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'db'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'desafio3'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres123')
}

REDIS_HOST = os.getenv('REDIS_HOST', 'cache')
REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))

# Conexão com Redis
def get_redis():
    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

# Conexão com PostgreSQL
def get_db():
    return psycopg2.connect(**DB_CONFIG)

# Inicializar banco
def init_db():
    max_retries = 10
    for i in range(max_retries):
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            # Criar tabela de tarefas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tarefas (
                    id SERIAL PRIMARY KEY,
                    titulo VARCHAR(200) NOT NULL,
                    descricao TEXT,
                    concluida BOOLEAN DEFAULT FALSE,
                    criada_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Inserir dados de exemplo se tabela estiver vazia
            cursor.execute('SELECT COUNT(*) FROM tarefas')
            if cursor.fetchone()[0] == 0:
                tarefas_exemplo = [
                    ('Configurar Docker', 'Instalar Docker e Docker Compose', True),
                    ('Criar serviço web', 'Desenvolver API Flask', True),
                    ('Configurar banco', 'Setup PostgreSQL com volume', True),
                    ('Adicionar cache', 'Integrar Redis para caching', False),
                    ('Documentar projeto', 'Escrever README completo', False),
                ]
                cursor.executemany(
                    'INSERT INTO tarefas (titulo, descricao, concluida) VALUES (%s, %s, %s)',
                    tarefas_exemplo
                )
            
            conn.commit()
            cursor.close()
            conn.close()
            print("Banco de dados inicializado com sucesso!")
            return True
        except Exception as e:
            print(f"Tentativa {i+1}/{max_retries} - Erro: {e}")
            time.sleep(2)
    return False

@app.route('/')
def home():
    return jsonify({
        'servico': 'Desafio 3 - Docker Compose',
        'versao': '1.0.0',
        'endpoints': {
            '/': 'Esta página',
            '/health': 'Status dos serviços',
            '/tarefas': 'Lista de tarefas (GET/POST)',
            '/tarefas/<id>': 'Tarefa específica (GET/PUT/DELETE)',
            '/stats': 'Estatísticas (com cache)'
        }
    })

@app.route('/health')
def health():
    status = {
        'web': 'online',
        'database': 'offline',
        'cache': 'offline'
    }
    
    # Verificar PostgreSQL
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT 1')
        cursor.close()
        conn.close()
        status['database'] = 'online'
    except:
        pass
    
    # Verificar Redis
    try:
        r = get_redis()
        r.ping()
        status['cache'] = 'online'
    except:
        pass
    
    all_online = all(s == 'online' for s in status.values())
    return jsonify({
        'status': 'healthy' if all_online else 'degraded',
        'services': status
    }), 200 if all_online else 503

@app.route('/tarefas', methods=['GET'])
def listar_tarefas():
    # Tentar buscar do cache primeiro
    r = get_redis()
    cached = r.get('tarefas:all')
    
    if cached:
        return jsonify({
            'fonte': 'cache',
            'tarefas': json.loads(cached)
        })
    
    # Buscar do banco
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, titulo, descricao, concluida, criada_em FROM tarefas ORDER BY id')
    tarefas = []
    for row in cursor.fetchall():
        tarefas.append({
            'id': row[0],
            'titulo': row[1],
            'descricao': row[2],
            'concluida': row[3],
            'criada_em': row[4].isoformat() if row[4] else None
        })
    cursor.close()
    conn.close()
    
    # Salvar no cache por 30 segundos
    r.setex('tarefas:all', 30, json.dumps(tarefas))
    
    return jsonify({
        'fonte': 'database',
        'tarefas': tarefas
    })

@app.route('/tarefas', methods=['POST'])
def criar_tarefa():
    dados = request.get_json()
    
    if not dados or 'titulo' not in dados:
        return jsonify({'erro': 'Título é obrigatório'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO tarefas (titulo, descricao) VALUES (%s, %s) RETURNING id',
        (dados['titulo'], dados.get('descricao', ''))
    )
    novo_id = cursor.fetchone()[0]
    conn.commit()
    cursor.close()
    conn.close()
    
    # Invalidar cache
    r = get_redis()
    r.delete('tarefas:all')
    
    return jsonify({
        'mensagem': 'Tarefa criada',
        'id': novo_id
    }), 201

@app.route('/tarefas/<int:id>', methods=['GET'])
def obter_tarefa(id):
    r = get_redis()
    cached = r.get(f'tarefa:{id}')
    
    if cached:
        return jsonify({
            'fonte': 'cache',
            'tarefa': json.loads(cached)
        })
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, titulo, descricao, concluida, criada_em FROM tarefas WHERE id = %s', (id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not row:
        return jsonify({'erro': 'Tarefa não encontrada'}), 404
    
    tarefa = {
        'id': row[0],
        'titulo': row[1],
        'descricao': row[2],
        'concluida': row[3],
        'criada_em': row[4].isoformat() if row[4] else None
    }
    
    r.setex(f'tarefa:{id}', 60, json.dumps(tarefa))
    
    return jsonify({
        'fonte': 'database',
        'tarefa': tarefa
    })

@app.route('/tarefas/<int:id>', methods=['PUT'])
def atualizar_tarefa(id):
    dados = request.get_json()
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id FROM tarefas WHERE id = %s', (id,))
    if not cursor.fetchone():
        cursor.close()
        conn.close()
        return jsonify({'erro': 'Tarefa não encontrada'}), 404
    
    campos = []
    valores = []
    
    if 'titulo' in dados:
        campos.append('titulo = %s')
        valores.append(dados['titulo'])
    if 'descricao' in dados:
        campos.append('descricao = %s')
        valores.append(dados['descricao'])
    if 'concluida' in dados:
        campos.append('concluida = %s')
        valores.append(dados['concluida'])
    
    if campos:
        valores.append(id)
        cursor.execute(f"UPDATE tarefas SET {', '.join(campos)} WHERE id = %s", valores)
        conn.commit()
    
    cursor.close()
    conn.close()
    
    # Invalidar cache
    r = get_redis()
    r.delete('tarefas:all', f'tarefa:{id}')
    
    return jsonify({'mensagem': 'Tarefa atualizada'})

@app.route('/tarefas/<int:id>', methods=['DELETE'])
def deletar_tarefa(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tarefas WHERE id = %s RETURNING id', (id,))
    deleted = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    
    if not deleted:
        return jsonify({'erro': 'Tarefa não encontrada'}), 404
    
    # Invalidar cache
    r = get_redis()
    r.delete('tarefas:all', f'tarefa:{id}')
    
    return jsonify({'mensagem': 'Tarefa deletada'})

@app.route('/stats')
def estatisticas():
    r = get_redis()
    cached = r.get('stats')
    
    if cached:
        stats = json.loads(cached)
        stats['fonte'] = 'cache'
        return jsonify(stats)
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM tarefas')
    total = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM tarefas WHERE concluida = TRUE')
    concluidas = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM tarefas WHERE concluida = FALSE')
    pendentes = cursor.fetchone()[0]
    
    cursor.close()
    conn.close()
    
    stats = {
        'total': total,
        'concluidas': concluidas,
        'pendentes': pendentes,
        'percentual_conclusao': round((concluidas / total * 100) if total > 0 else 0, 2)
    }
    
    r.setex('stats', 15, json.dumps(stats))
    stats['fonte'] = 'database'
    
    return jsonify(stats)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
