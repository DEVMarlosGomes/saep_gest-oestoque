-- saep_db.sql
-- Database: saep_db (SQL for PostgreSQL/MySQL style; demo app uses SQLite)
-- Tables: users, products, stock_movements

-- USERS
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) DEFAULT 'almoxarife'
);

-- PRODUCTS
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    material VARCHAR(50),
    size VARCHAR(50),
    weight DECIMAL(10,3),
    min_stock INTEGER DEFAULT 0,
    quantity INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- STOCK MOVEMENTS
CREATE TABLE IF NOT EXISTS stock_movements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    change INTEGER NOT NULL, -- positive for entry, negative for exit
    type VARCHAR(20) NOT NULL, -- 'entrada' or 'saida'
    note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Sample data: at least 3 records per table
INSERT INTO users (username, password, full_name, role) VALUES
('admin', 'adminpass', 'Administrador Sistema', 'admin'),
('joao', 'joaopass', 'João Silva', 'almoxarife'),
('maria', 'mariapass', 'Maria Souza', 'almoxarife');

INSERT INTO products (sku, name, description, material, size, weight, min_stock, quantity) VALUES
('MT-001', 'Martelo de Aço com Cabo de Madeira', 'Cabeça em aço forjado; cabo madeira', 'Aço/Madeira', 'Médio', 0.750, 5, 12),
('CF-010', 'Chave de Fenda Ponta Imantada', 'Revestimento isolante, ponta imantada', 'Aço/Revest.', 'Padrão', 0.120, 10, 8),
('AL-500', 'Alicate Universal', 'Alicate multifuncional, corte e pressão', 'Aço', 'Grande', 0.450, 3, 4);

INSERT INTO stock_movements (product_id, user_id, change, type, note) VALUES
(1, 2, 10, 'entrada', 'Recebimento fornecedor Lote A'),
(1, 2, -3, 'saida', 'Liberado para produção - Ordem 1023'),
(2, 3, 20, 'entrada', 'Reposição estoque'),
(2, 3, -12, 'saida', 'Venda direta - pedido 558'),
(3, 2, 5, 'entrada', 'Separado de contigência'),
(3, 2, -1, 'saida', 'Uso interno');

-- End of script
