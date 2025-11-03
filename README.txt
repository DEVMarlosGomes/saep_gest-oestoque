SAEP - Sistema de Gestão de Estoque (Entrega para atividade)

Conteúdo:
1) saep_db.sql - script de criação e população do banco (Postgres/Sql compatible).
2) der_saep_db.png - Diagrama Entidade-Relacionamento.
3) sistema/ - código-fonte de exemplo em Flask (usa SQLite para demo).
   - app.py
   - templates/
     - login.html, dashboard.html, products.html, product_form.html, stock.html

Como usar (demo local):
1. Instalar dependências: pip install flask flask_sqlalchemy
2. Executar: python app.py
3. Acessar: http://127.0.0.1:5000/login
   Usuário demo: admin / adminpass

Observações:
- O app de exemplo usa SQLite como SGBD para facilitar execução local. Recomenda-se PostgreSQL 14/15 em produção.
- O script SQL (saep_db.sql) contém comandos compatíveis com sistemas relacionais e amostras de dados.
