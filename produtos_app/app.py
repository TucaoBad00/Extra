from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)
DB_NAME = "produtos.db"

def init_db():
    """Inicializa o banco de dados com as tabelas necessárias"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Tabela de categorias
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE
        )
    ''')
    
    # Tabela de produtos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            descricao TEXT,
            preco REAL NOT NULL,
            categoria_id INTEGER NOT NULL,
            FOREIGN KEY (categoria_id) REFERENCES categorias(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db_connection():
    """Retorna uma conexão com o banco de dados"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

# ============ ROTAS DA API ============

# 1. Cadastrar categoria
@app.route('/api/categorias', methods=['POST'])
def cadastrar_categoria():
    data = request.get_json()
    
    if not data or 'nome' not in data:
        return jsonify({'erro': 'Nome da categoria é obrigatório'}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO categorias (nome) VALUES (?)', (data['nome'],))
        conn.commit()
        categoria_id = cursor.lastrowid
        conn.close()
        
        return jsonify({'id': categoria_id, 'nome': data['nome']}), 201
    except sqlite3.IntegrityError:
        return jsonify({'erro': 'Categoria já existe'}), 409

# 2. Cadastrar produto
@app.route('/api/produtos', methods=['POST'])
def cadastrar_produto():
    data = request.get_json()
    
    # Validação dos campos obrigatórios
    required_fields = ['nome', 'preco', 'categoria_id']
    for field in required_fields:
        if field not in data:
            return jsonify({'erro': f'Campo {field} é obrigatório'}), 400
    
    # Verificar se a categoria existe
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM categorias WHERE id = ?', (data['categoria_id'],))
    categoria = cursor.fetchone()
    
    if not categoria:
        conn.close()
        return jsonify({'erro': 'Categoria não encontrada'}), 404
    
    try:
        cursor.execute('''
            INSERT INTO produtos (nome, descricao, preco, categoria_id)
            VALUES (?, ?, ?, ?)
        ''', (
            data['nome'],
            data.get('descricao', ''),
            data['preco'],
            data['categoria_id']
        ))
        conn.commit()
        produto_id = cursor.lastrowid
        conn.close()
        
        return jsonify({
            'id': produto_id,
            'nome': data['nome'],
            'descricao': data.get('descricao', ''),
            'preco': data['preco'],
            'categoria_id': data['categoria_id']
        }), 201
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

# 3. Listar todos os produtos com o nome da categoria
@app.route('/api/produtos', methods=['GET'])
def listar_produtos():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.id, p.nome, p.descricao, p.preco, p.categoria_id, c.nome as categoria_nome
        FROM produtos p
        JOIN categorias c ON p.categoria_id = c.id
        ORDER BY p.id
    ''')
    produtos = cursor.fetchall()
    conn.close()
    
    result = []
    for p in produtos:
        result.append({
            'id': p['id'],
            'nome': p['nome'],
            'descricao': p['descricao'],
            'preco': p['preco'],
            'categoria_id': p['categoria_id'],
            'categoria_nome': p['categoria_nome']
        })
    
    return jsonify(result)

# 4. Buscar produto por ID
@app.route('/api/produtos/<int:produto_id>', methods=['GET'])
def buscar_produto(produto_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.id, p.nome, p.descricao, p.preco, p.categoria_id, c.nome as categoria_nome
        FROM produtos p
        JOIN categorias c ON p.categoria_id = c.id
        WHERE p.id = ?
    ''', (produto_id,))
    produto = cursor.fetchone()
    conn.close()
    
    if not produto:
        return jsonify({'erro': 'Produto não encontrado'}), 404
    
    return jsonify({
        'id': produto['id'],
        'nome': produto['nome'],
        'descricao': produto['descricao'],
        'preco': produto['preco'],
        'categoria_id': produto['categoria_id'],
        'categoria_nome': produto['categoria_nome']
    })

# 5. Deletar categoria (só se não houver produtos associados)
@app.route('/api/categorias/<int:categoria_id>', methods=['DELETE'])
def deletar_categoria(categoria_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Verificar se existem produtos associados
    cursor.execute('SELECT COUNT(*) as count FROM produtos WHERE categoria_id = ?', (categoria_id,))
    result = cursor.fetchone()
    
    if result['count'] > 0:
        conn.close()
        return jsonify({'erro': 'Não é possível excluir categoria com produtos associados'}), 409
    
    # Verificar se a categoria existe
    cursor.execute('SELECT id FROM categorias WHERE id = ?', (categoria_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'erro': 'Categoria não encontrada'}), 404
    
    # Deletar a categoria
    cursor.execute('DELETE FROM categorias WHERE id = ?', (categoria_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'mensagem': 'Categoria excluída com sucesso'})

# Rota para listar categorias (utilitário para o frontend)
@app.route('/api/categorias', methods=['GET'])
def listar_categorias():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, nome FROM categorias ORDER BY nome')
    categorias = cursor.fetchall()
    conn.close()
    
    result = [{'id': c['id'], 'nome': c['nome']} for c in categorias]
    return jsonify(result)

# Servir o frontend
@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5001)