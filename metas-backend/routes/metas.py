from flask import Blueprint, request, jsonify
from database import get_db_connection
from models.meta import Meta
from datetime import datetime
import json

metas_bp = Blueprint('metas', __name__)

@metas_bp.route('/metas', methods=['POST'])
def criar_meta():
    """Create new goal."""
    try:
        data = request.get_json()
        
        if not data.get('titulo'):
            return jsonify({'erro': 'Title is required'}), 400
        
        if len(data.get('titulo', '').strip()) < 3:
            return jsonify({'erro': 'Title must have at least 3 characters'}), 400
        
        if data.get('prazo'):
            try:
                prazo_date = datetime.strptime(data.get('prazo'), '%Y-%m-%d')
                if prazo_date.date() < datetime.now().date():
                    return jsonify({'erro': 'Deadline cannot be in the past'}), 400
            except ValueError:
                return jsonify({'erro': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO metas (titulo, descricao, categoria, prazo, status, prioridade, cor_tema, submetas, data_criacao, data_atualizacao)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('titulo'),
            data.get('descricao'),
            data.get('categoria', 'geral'),
            data.get('prazo'),
            data.get('status', 'pendente'),
            data.get('prioridade', 1),
            data.get('cor_tema', '#3498DB'),
            data.get('submetas'),
            datetime.now().isoformat(),
            datetime.now().isoformat()
        ))
        
        meta_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'id': meta_id,
            'mensagem': 'Goal created successfully!',
            'titulo': data.get('titulo')
        }), 201
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@metas_bp.route('/metas', methods=['GET'])
def listar_metas():
    """List all goals."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM metas ORDER BY data_criacao DESC')
        rows = cursor.fetchall()
        
        metas_lista = []
        for row in rows:
            meta = Meta.from_db_row(row)
            if meta:
                metas_lista.append(meta.to_dict())
        
        conn.close()
        
        return jsonify({
            'metas': metas_lista,
            'total': len(metas_lista)
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@metas_bp.route('/metas/<int:meta_id>', methods=['GET'])
def buscar_meta(meta_id):
    """Get specific goal by ID."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM metas WHERE id = ?', (meta_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return jsonify({'erro': 'Goal not found'}), 404
        
        meta = Meta.from_db_row(row)
        if meta:
            return jsonify(meta.to_dict()), 200
        else:
            return jsonify({'erro': 'Error converting goal'}), 500
            
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@metas_bp.route('/metas/<int:meta_id>', methods=['PUT'])
def atualizar_meta(meta_id):
    """Update existing goal."""
    try:
        data = request.get_json()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM metas WHERE id = ?', (meta_id,))
        meta_atual = cursor.fetchone()
        
        if not meta_atual:
            conn.close()
            return jsonify({'erro': 'Goal not found'}), 404
        
        campos_update = []
        valores = []
        
        if 'titulo' in data:
            campos_update.append('titulo = ?')
            valores.append(data['titulo'])
            
        if 'descricao' in data:
            campos_update.append('descricao = ?')
            valores.append(data['descricao'])
            
        if 'categoria' in data:
            campos_update.append('categoria = ?')
            valores.append(data['categoria'])
            
        if 'prazo' in data:
            campos_update.append('prazo = ?')
            valores.append(data['prazo'])
            
        if 'status' in data:
            campos_update.append('status = ?')
            valores.append(data['status'])
            
        if 'prioridade' in data:
            campos_update.append('prioridade = ?')
            valores.append(data['prioridade'])
            
        if 'cor_tema' in data:
            campos_update.append('cor_tema = ?')
            valores.append(data['cor_tema'])
        
        if 'submetas' in data:
            campos_update.append('submetas = ?')
            valores.append(data['submetas'])
        
        campos_update.append('data_atualizacao = ?')
        valores.append(datetime.now().isoformat())
        valores.append(meta_id)
        
        query = f"UPDATE metas SET {', '.join(campos_update)} WHERE id = ?"
        cursor.execute(query, valores)
        
        conn.commit()
        conn.close()
        
        return jsonify({'mensagem': 'Goal updated successfully!'}), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@metas_bp.route('/metas/<int:meta_id>', methods=['DELETE'])
def deletar_meta(meta_id):
    """Delete goal."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM metas WHERE id = ?', (meta_id,))
        meta = cursor.fetchone()
        if not meta:
            conn.close()
            return jsonify({'erro': 'Goal not found'}), 404
        
        cursor.execute('DELETE FROM metas WHERE id = ?', (meta_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'mensagem': 'Goal deleted successfully!'}), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500