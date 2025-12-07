-- Script de inicialização do banco de dados
-- Este script é executado automaticamente quando o container é criado

-- Criar tabela de usuários
CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ativo BOOLEAN DEFAULT TRUE
);

-- Criar tabela de produtos
CREATE TABLE IF NOT EXISTS produtos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    preco DECIMAL(10, 2) NOT NULL,
    estoque INTEGER DEFAULT 0,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Inserir dados de exemplo
INSERT INTO usuarios (nome, email) VALUES
    ('João Silva', 'joao.silva@email.com'),
    ('Maria Santos', 'maria.santos@email.com'),
    ('Pedro Oliveira', 'pedro.oliveira@email.com'),
    ('Ana Costa', 'ana.costa@email.com'),
    ('Carlos Ferreira', 'carlos.ferreira@email.com');

INSERT INTO produtos (nome, preco, estoque) VALUES
    ('Notebook', 2500.00, 10),
    ('Mouse Wireless', 89.90, 50),
    ('Teclado Mecânico', 350.00, 25),
    ('Monitor 24"', 899.00, 15),
    ('Webcam HD', 199.00, 30);

-- Mostrar dados inseridos
SELECT 'Dados inicializados com sucesso!' as status;
