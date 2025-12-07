import psycopg2
import os
import time
from datetime import datetime

def conectar_banco():
    """Conecta ao PostgreSQL usando variáveis de ambiente"""
    max_tentativas = 10
    tentativa = 0
    
    while tentativa < max_tentativas:
        try:
            conn = psycopg2.connect(
                host=os.getenv('DB_HOST', 'db'),
                port=os.getenv('DB_PORT', '5432'),
                database=os.getenv('DB_NAME', 'desafio2'),
                user=os.getenv('DB_USER', 'postgres'),
                password=os.getenv('DB_PASSWORD', 'postgres123')
            )
            return conn
        except psycopg2.OperationalError as e:
            tentativa += 1
            print(f"Tentativa {tentativa}/{max_tentativas} - Aguardando banco de dados...")
            time.sleep(2)
    
    raise Exception("Não foi possível conectar ao banco de dados")

def exibir_dados():
    """Lê e exibe os dados do banco"""
    print("=" * 60)
    print("  LEITOR DE DADOS - DESAFIO 2: VOLUMES E PERSISTÊNCIA")
    print("=" * 60)
    print(f"  Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    conn = conectar_banco()
    cursor = conn.cursor()
    
    # Ler usuários
    print("\n📋 TABELA: USUARIOS")
    print("-" * 60)
    cursor.execute("SELECT id, nome, email, data_cadastro, ativo FROM usuarios ORDER BY id")
    usuarios = cursor.fetchall()
    
    print(f"{'ID':<5} {'Nome':<20} {'Email':<30} {'Ativo':<6}")
    print("-" * 60)
    for user in usuarios:
        status = "✅" if user[4] else "❌"
        print(f"{user[0]:<5} {user[1]:<20} {user[2]:<30} {status:<6}")
    
    print(f"\nTotal de usuários: {len(usuarios)}")
    
    # Ler produtos
    print("\n📦 TABELA: PRODUTOS")
    print("-" * 60)
    cursor.execute("SELECT id, nome, preco, estoque FROM produtos ORDER BY id")
    produtos = cursor.fetchall()
    
    print(f"{'ID':<5} {'Nome':<25} {'Preço':<12} {'Estoque':<10}")
    print("-" * 60)
    for prod in produtos:
        print(f"{prod[0]:<5} {prod[1]:<25} R$ {prod[2]:<9.2f} {prod[3]:<10}")
    
    print(f"\nTotal de produtos: {len(produtos)}")
    
    cursor.close()
    conn.close()
    
    print("\n" + "=" * 60)
    print("  Leitura concluída com sucesso!")
    print("  Os dados acima foram persistidos no volume Docker.")
    print("=" * 60)

if __name__ == "__main__":
    exibir_dados()
