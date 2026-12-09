import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask


PASTA_PROJETO = Path(__file__).resolve().parent

# Mantém as conexões existentes apontando para o banco do projeto.
os.chdir(PASTA_PROJETO)

# Carrega as credenciais do .env.
# Variáveis configuradas pela hospedagem têm prioridade.
load_dotenv(PASTA_PROJETO / ".env", override=False)

app = Flask(__name__)


def get_db_connection():
    conn = sqlite3.connect(PASTA_PROJETO / "glace.db")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ingredientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                quantidade REAL NOT NULL DEFAULT 0,
                un_medida TEXT NOT NULL,
                custo_medio_base REAL NOT NULL DEFAULT 0,
                estoque_minimo REAL DEFAULT 5.0
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS gtin_ingredientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ingrediente_id INTEGER,
                gtin TEXT UNIQUE NOT NULL,
                conteudo_por_embalagem REAL NOT NULL,
                FOREIGN KEY (ingrediente_id)
                    REFERENCES ingredientes (id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS categorias_receitas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS receitas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                categoria_id INTEGER,
                nome TEXT NOT NULL,
                preco_venda REAL NOT NULL,
                tempo INTEGER,
                preparo TEXT,
                FOREIGN KEY (categoria_id)
                    REFERENCES categorias_receitas (id)
                    ON DELETE SET NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS receita_ingredientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                receita_id INTEGER,
                ingrediente_id INTEGER,
                quantidade REAL NOT NULL,
                FOREIGN KEY (receita_id)
                    REFERENCES receitas (id)
                    ON DELETE CASCADE,
                FOREIGN KEY (ingrediente_id)
                    REFERENCES ingredientes (id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS historico_precos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ingrediente_id INTEGER,
                preco_unitario REAL NOT NULL,
                data_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ingrediente_id)
                    REFERENCES ingredientes (id)
                    ON DELETE CASCADE
            )
        """)

        conn.commit()
    finally:
        conn.close()


from blueprints.ingredientes import ingredientes_bp
from blueprints.pedidos import pedidos_bp
from blueprints.receitas import receitas_bp
from blueprints.dashboard import dashboard_bp
from blueprints.ia import ia_bp

app.register_blueprint(ingredientes_bp)
app.register_blueprint(pedidos_bp)
app.register_blueprint(receitas_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(ia_bp)


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5001, debug=False)