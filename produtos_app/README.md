# Aplicação de Gerenciamento de Produtos e Categorias

## 📋 Descrição
Aplicação web completa (backend + frontend) para cadastrar produtos e suas respectivas categorias. Um produto pertence a uma única categoria.

## 🛠️ Tecnologias
- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, JavaScript
- **Banco de Dados**: SQLite

## 📦 Endpoints da API

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/categorias` | Cadastrar categoria |
| GET | `/api/categorias` | Listar todas as categorias |
| DELETE | `/api/categorias/<id>` | Deletar categoria (sem produtos associados) |
| POST | `/api/produtos` | Cadastrar produto |
| GET | `/api/produtos` | Listar todos os produtos com categoria |
| GET | `/api/produtos/<id>` | Buscar produto por ID |

## 🚀 Como Executar

### 1. Instalar dependências
```bash
pip install -r requirements.txt
```

### 2. Executar a aplicação
```bash
python app.py
```

### 3. Acessar no navegador
```
http://localhost:5000
```

## 📁 Estrutura do Projeto
```
produtos_app/
├── app.py              # Backend Flask
├── requirements.txt    # Dependências
└── templates/
    └── index.html      # Frontend
```

## 💡 Funcionalidades
- ✅ Cadastrar categoria
- ✅ Cadastrar produto (com categoria)
- ✅ Listar todos os produtos com nome da categoria
- ✅ Buscar produto por ID
- ✅ Deletar categoria (apenas se não houver produtos associados)
- ✅ Interface web intuitiva com abas