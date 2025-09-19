import sqlite3
import os
import json
from datetime import datetime

DATABASE_PATH = "metas.db"

def init_db():
    """Initialize database with goals table and sample data."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    create_table_sql = """
    CREATE TABLE IF NOT EXISTS metas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo VARCHAR(200) NOT NULL,
        descricao TEXT,
        categoria VARCHAR(50) DEFAULT 'geral',
        data_inicio DATE,
        prazo DATE,
        status VARCHAR(20) DEFAULT 'pendente',
        prioridade INTEGER DEFAULT 1,
        cor_tema VARCHAR(7) DEFAULT '#3498DB',
        submetas TEXT,
        data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP,
        data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """
    cursor.execute(create_table_sql)

    sample_goals = [
        {
            'titulo': 'Learn Python',
            'descricao': 'Learn Python to create a goal management system',
            'categoria': 'programming',
            'data_inicio': '2025-01-01',
            'prazo': '2025-12-31',
            'status': 'pendente',
            'prioridade': 1,
            'cor_tema': '#3498DB',
            'submetas': json.dumps([
                {"texto": "Install Python", "concluida": True},
                {"texto": "First Hello World", "concluida": True},
                {"texto": "Learn variables", "concluida": False},
                {"texto": "Build a project", "concluida": False}
            ]),
            'data_criacao': '2025-01-01',
        },
        {
            'titulo': 'Exercise regularly',
            'descricao': 'Exercise to stay in shape',
            'categoria': 'health',
            'data_inicio': '2025-01-01',
            'prazo': '2025-12-31',
            'status': 'pendente',
            'prioridade': 1,
            'cor_tema': '#3498DB',
            'submetas': json.dumps([
                {"texto": "Monday - Running", "concluida": True},
                {"texto": "Wednesday - Gym", "concluida": True},
                {"texto": "Friday - Swimming", "concluida": False}
            ]),
            'data_criacao': '2025-01-01',
        }
    ]

    cursor.execute("SELECT COUNT(*) FROM metas")
    if cursor.fetchone()[0] == 0:
        insert_sql = """
            INSERT INTO metas 
            (titulo, descricao, categoria, data_inicio, prazo, status, prioridade, cor_tema, submetas)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        for meta in sample_goals:
            cursor.execute(insert_sql, (
                meta['titulo'],
                meta['descricao'],
                meta['categoria'],
                meta['data_inicio'],
                meta['prazo'],
                meta['status'],
                meta['prioridade'],
                meta['cor_tema'],
                meta['submetas']
            ))
    conn.commit()
    conn.close()

def get_db_connection():
    """Get database connection with row factory."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def test_connection():
    """Test database connection and display goals."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM metas")
    metas = cursor.fetchall()
    
    print(f"TOTAL GOALS FOUND: {len(metas)}") 
    
    for i, meta in enumerate(metas, 1):
        print(f"Goal {i}: {meta['titulo']} (Category: {meta['categoria']})")
        
        if meta['submetas']:
            submetas = json.loads(meta['submetas'])
            print(f"  └── {len(submetas)} subgoals")

    conn.close()

if __name__ == "__main__":
    init_db()
    test_connection()
