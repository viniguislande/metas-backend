from flask import Flask, request
from flask_cors import CORS
from flask_restx import Api, Resource, fields
from database import init_db, get_db_connection
from models.meta import Meta
from datetime import datetime
import json

# Criar aplicação Flask
app = Flask(__name__)
CORS(app)

# Adicionar rota home ANTES da configuração da API para evitar conflitos
@app.route('/')
def home():
    """Página inicial da API com documentação"""
    return {
        'mensagem': 'FYNNA Goals API running!',
        'versao': '1.0.0',
        'swagger_docs': 'http://localhost:5000/docs/',
        'endpoints': [
            'GET / - This page',
            'GET /docs/ - Swagger Documentation',
            'GET /health - API status',
            'GET /metas - List all goals',
            'POST /metas - Create new goal',
            'GET /metas/{id} - Get specific goal',
            'PUT /metas/{id} - Update goal',
            'DELETE /metas/{id} - Delete goal'
        ]
    }

# Configurar Flask-RESTX para Swagger
api = Api(
    app,
    version='1.0.0',
    title='FYNNA - Goals Management API',
    description='Sistema inteligente de gerenciamento de metas progressivas',
    doc='/docs/',
    prefix=''  # MUDANÇA: Remover /api para rotas ficarem /metas
)

# Modelos Swagger para documentação
meta_model = api.model('Meta', {
    'titulo': fields.String(required=True, description='Título da meta', example='Aprender Python'),
    'descricao': fields.String(description='Descrição detalhada da meta', example='Completar curso de Python avançado'),
    'categoria': fields.String(description='Categoria da meta', example='estudos'),
    'prazo': fields.String(description='Data limite (YYYY-MM-DD)', example='2025-12-31'),
    'status': fields.String(description='Status atual', example='pendente'),
    'prioridade': fields.Integer(description='Nível de prioridade (1-5)', example=1),
    'cor_tema': fields.String(description='Cor do tema', example='#3498DB'),
    'submetas': fields.String(description='JSON de submetas', example='[{"texto":"Estudar 2h por dia","concluida":false}]')
})

meta_response = api.model('MetaResponse', {
    'id': fields.Integer(description='ID da meta', example=1),
    'titulo': fields.String(description='Título da meta'),
    'descricao': fields.String(description='Descrição da meta'),
    'categoria': fields.String(description='Categoria'),
    'prazo': fields.String(description='Data limite'),
    'status': fields.String(description='Status'),
    'prioridade': fields.Integer(description='Prioridade'),
    'cor_tema': fields.String(description='Cor do tema'),
    'submetas': fields.String(description='Submetas em JSON'),
    'data_criacao': fields.String(description='Data de criação'),
    'data_atualizacao': fields.String(description='Data de atualização')
})

@api.route('/health')
class HealthAPI(Resource):
    def get(self):
        """Health check endpoint."""
        return {
            'status': 'OK',
            'timestamp': datetime.now().isoformat(),
            'database': 'Connected',
            'message': 'FYNNA Goals API is running perfectly!'
        }

@api.route('/metas')
class MetasListAPI(Resource):
    def get(self):
        """Listar todas as metas"""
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

            return {
                'metas': metas_lista,
                'total': len(metas_lista)
            }, 200

        except Exception as e:
            return {'erro': str(e)}, 500

    @api.expect(meta_model)
    @api.marshal_with(meta_response, code=201)
    def post(self):
        """Criar nova meta"""
        try:
            data = request.get_json()

            if not data.get('titulo'):
                return {'erro': 'Titulo e obrigatorio'}, 400

            if len(data.get('titulo', '').strip()) < 3:
                return {'erro': 'Titulo deve ter pelo menos 3 caracteres'}, 400

            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO metas (titulo, descricao, categoria, prazo, status, prioridade, cor_tema, submetas, data_criacao, data_atualizacao)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            ''', (
                data.get('titulo'),
                data.get('descricao'),
                data.get('categoria', 'geral'),
                data.get('prazo'),
                data.get('status', 'pendente'),
                data.get('prioridade', 1),
                data.get('cor_tema', '#3498DB'),
                data.get('submetas')
            ))

            meta_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return {
                'id': meta_id,
                'mensagem': 'Meta criada com sucesso!',
                'titulo': data.get('titulo')
            }, 201

        except Exception as e:
            return {'erro': str(e)}, 500

@api.route('/metas/<int:meta_id>')
class MetaAPI(Resource):
    def get(self, meta_id):
        """Buscar meta especifica"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM metas WHERE id = ?', (meta_id,))
            row = cursor.fetchone()
            conn.close()

            if not row:
                return {'erro': 'Meta nao encontrada'}, 404

            meta = Meta.from_db_row(row)
            if meta:
                return meta.to_dict(), 200
            else:
                return {'erro': 'Erro ao converter meta'}, 500

        except Exception as e:
            return {'erro': str(e)}, 500

    @api.expect(meta_model)
    def put(self, meta_id):
        """Atualizar meta"""
        try:
            data = request.get_json()

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM metas WHERE id = ?', (meta_id,))
            meta_atual = cursor.fetchone()

            if not meta_atual:
                conn.close()
                return {'erro': 'Meta nao encontrada'}, 404

            campos_update = []
            valores = []

            for campo in ['titulo', 'descricao', 'categoria', 'prazo', 'status', 'prioridade', 'cor_tema', 'submetas']:
                if campo in data:
                    campos_update.append(f'{campo} = ?')
                    valores.append(data[campo])

            if campos_update:
                campos_update.append('data_atualizacao = datetime("now")')
                valores.append(meta_id)

                query = f"UPDATE metas SET {', '.join(campos_update)} WHERE id = ?"
                cursor.execute(query, valores)

                conn.commit()

            conn.close()

            return {'mensagem': 'Meta atualizada com sucesso!'}, 200

        except Exception as e:
            return {'erro': str(e)}, 500

    def delete(self, meta_id):
        """Deletar meta"""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM metas WHERE id = ?', (meta_id,))
            meta = cursor.fetchone()
            if not meta:
                conn.close()
                return {'erro': 'Meta nao encontrada'}, 404

            cursor.execute('DELETE FROM metas WHERE id = ?', (meta_id,))
            conn.commit()
            conn.close()

            return {'mensagem': 'Meta deletada com sucesso!'}, 200

        except Exception as e:
            return {'erro': str(e)}, 500


def create_app():
    """Factory function para criar a aplicacao."""
    try:
        init_db()
        print("[OK] Database initialized successfully!")
    except Exception as e:
        print(f"[ERROR] Database initialization failed: {e}")

    return app

if __name__ == '__main__':
    app = create_app()

    print("[INIT] Starting FYNNA Goals API...")
    print("[INFO] Available endpoints:")
    print("   * http://localhost:5000/ (home)")
    print("   * http://localhost:5000/docs/ (SWAGGER DOCUMENTATION)")
    print("   * http://localhost:5000/health (status)")
    print("   * http://localhost:5000/metas (CRUD goals)")
    print("[SWAGGER] Access documentation at: http://localhost:5000/docs/")
    print("\n[INFO] Press Ctrl+C to stop the server")

    app.run(
        debug=True,
        host='127.0.0.1',
        port=5000,
        use_reloader=True
    )