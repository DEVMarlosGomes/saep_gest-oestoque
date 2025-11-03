from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from functools import wraps
from dotenv import load_dotenv
import os

# Carrega variáveis do .env
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")

# Conexão com Supabase (PostgreSQL)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URL")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ============================
# MODELS
# ============================
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100))
    role = db.Column(db.String(20), default='almoxarife')

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    material = db.Column(db.String(50))
    size = db.Column(db.String(50))
    weight = db.Column(db.Float)
    min_stock = db.Column(db.Integer, default=0)
    quantity = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class StockMovement(db.Model):
    __tablename__ = 'stock_movements'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    change = db.Column(db.Integer, nullable=False)
    type = db.Column(db.String(20), nullable=False)
    note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    product = db.relationship('Product', backref='movements')
    user = db.relationship('User')

# ============================
# LOGIN REQUIRED DECORATOR
# ============================
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Acesso negado. Faça login.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ============================
# INIT DEMO DB
# ============================
def create_demo_db():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        u1 = User(username='admin', password='adminpass', full_name='Administrador Sistema', role='admin')
        u2 = User(username='joao', password='joaopass', full_name='João Silva')
        u3 = User(username='maria', password='mariapass', full_name='Maria Souza')
        db.session.add_all([u1, u2, u3])
        p1 = Product(sku='MT-001', name='Martelo de Aço com Cabo de Madeira', material='Aço/Madeira', size='Médio', weight=0.75, min_stock=5, quantity=12)
        p2 = Product(sku='CF-010', name='Chave de Fenda Ponta Imantada', material='Aço/Revest.', size='Padrão', weight=0.12, min_stock=10, quantity=8)
        p3 = Product(sku='AL-500', name='Alicate Universal', material='Aço', size='Grande', weight=0.45, min_stock=3, quantity=4)
        db.session.add_all([p1, p2, p3])
        db.session.commit()

# Executa uma vez antes da primeira requisição
@app.before_request
def init_db_once():
    if not hasattr(app, 'db_initialized'):
        create_demo_db()
        app.db_initialized = True

# ============================
# ROUTES - AUTHENTICATION
# ============================
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            session['full_name'] = user.full_name
            flash('Login realizado com sucesso.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuário ou senha inválidos.', 'danger')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('login'))

# ============================
# DASHBOARD
# ============================
@app.route('/')
@login_required
def dashboard():
    username = session.get('full_name') or session.get('username')
    low_products = Product.query.filter(Product.quantity < Product.min_stock).all()
    return render_template('dashboard.html', username=username, low_products=low_products)

# ============================
# PRODUCTS CRUD
# ============================
@app.route('/products')
@login_required
def products():
    q = request.args.get('q','').strip()
    products = Product.query.all()
    if q:
        products = Product.query.filter(Product.name.ilike(f'%{q}%') | Product.sku.ilike(f'%{q}%')).all()
    products = sorted(products, key=lambda p: p.name.lower())
    return render_template('products.html', products=products, q=q)

@app.route('/products/add', methods=['GET','POST'])
@login_required
def add_product():
    if request.method == 'POST':
        sku = request.form['sku'].strip()
        name = request.form['name'].strip()
        try:
            weight = float(request.form.get('weight') or 0)
            min_stock = int(request.form.get('min_stock') or 0)
            quantity = int(request.form.get('quantity') or 0)
        except ValueError:
            flash('Erro nos campos numéricos.', 'danger')
            return redirect(url_for('add_product'))
        if not sku or not name:
            flash('SKU e Nome são obrigatórios.', 'danger')
            return redirect(url_for('add_product'))
        p = Product(
            sku=sku,
            name=name,
            description=request.form.get('description'),
            material=request.form.get('material'),
            size=request.form.get('size'),
            weight=weight,
            min_stock=min_stock,
            quantity=quantity
        )
        db.session.add(p)
        db.session.commit()
        flash('Produto cadastrado.', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', action='add')

@app.route('/products/edit/<int:id>', methods=['GET','POST'])
@login_required
def edit_product(id):
    p = Product.query.get_or_404(id)
    if request.method == 'POST':
        p.sku = request.form['sku'].strip()
        p.name = request.form['name'].strip()
        p.description = request.form.get('description')
        p.material = request.form.get('material')
        p.size = request.form.get('size')
        try:
            p.weight = float(request.form.get('weight') or 0)
            p.min_stock = int(request.form.get('min_stock') or 0)
            p.quantity = int(request.form.get('quantity') or 0)
        except ValueError:
            flash('Erro nos campos numéricos.', 'danger')
            return redirect(url_for('edit_product', id=id))
        db.session.commit()
        flash('Produto atualizado.', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', action='edit', product=p)

@app.route('/products/delete/<int:id>', methods=['POST'])
@login_required
def delete_product(id):
    p = Product.query.get_or_404(id)
    db.session.delete(p)
    db.session.commit()
    flash('Produto excluído.', 'info')
    return redirect(url_for('products'))

# ============================
# STOCK MANAGEMENT
# ============================
@app.route('/stock', methods=['GET','POST'])
@login_required
def stock():
    products = Product.query.order_by(Product.name).all()
    if request.method == 'POST':
        product_id = int(request.form['product_id'])
        typ = request.form['type']
        try:
            qty = int(request.form['quantity'])
        except ValueError:
            flash('Quantidade inválida.', 'danger')
            return redirect(url_for('stock'))
        p = Product.query.get_or_404(product_id)
        change = qty if typ == 'entrada' else -qty
        p.quantity += change
        mv = StockMovement(
            product_id=product_id,
            user_id=session['user_id'],
            change=change,
            type=typ,
            note=request.form.get('note')
        )
        db.session.add(mv)
        db.session.commit()
        flash('Movimentação registrada.', 'success')
        return redirect(url_for('stock'))

    movements = StockMovement.query.order_by(StockMovement.created_at.desc()).limit(50).all()
    low_products = Product.query.filter(Product.quantity < Product.min_stock).all()
    return render_template('stock.html', products=products, movements=movements, low_products=low_products)

# ============================
# RUN APP
# ============================
if __name__ == '__main__':
    app.run(debug=True)
