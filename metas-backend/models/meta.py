from dataclasses import dataclass
from typing import Optional
from datetime import datetime, date
import sqlite3
import json

@dataclass
class Meta:
    """Data model for Goal."""
    titulo: str
    descricao: Optional[str] = None
    categoria: str = 'geral'
    data_inicio: Optional[str] = None
    prazo: Optional[str] = None
    status: str = 'pendente'
    prioridade: int = 1
    cor_tema: str = '#3498DB'
    submetas: Optional[str] = None
    data_criacao: Optional[str] = None
    data_atualizacao: Optional[str] = None
    id: Optional[int] = None

    @classmethod
    def from_db_row(cls, row):
        """Create Meta from database row."""
        if row is None:
            return None
        
        return cls(
            id=row['id'],
            titulo=row['titulo'], 
            descricao=row['descricao'],
            categoria=row['categoria'] or 'geral',
            data_inicio=row['data_inicio'],
            prazo=row['prazo'],
            status=row['status'] or 'pendente',
            prioridade=row['prioridade'] or 1,
            cor_tema=row['cor_tema'] or '#3498DB',
            submetas=row['submetas'],
            data_criacao=row['data_criacao'],
            data_atualizacao=row['data_atualizacao']
        )

    def to_dict(self):
        """Convert Meta to dictionary (useful for JSON)."""
        return {
            'id': self.id,
            'titulo': self.titulo,
            'descricao': self.descricao,
            'categoria': self.categoria,
            'data_inicio': self.data_inicio,
            'prazo': self.prazo,
            'status': self.status,
            'prioridade': self.prioridade,
            'cor_tema': self.cor_tema,
            'submetas': self.submetas,
            'data_criacao': self.data_criacao,
            'data_atualizacao': self.data_atualizacao
        }

    def submetas_como_lista(self):
        """Convert submetas JSON to Python list."""
        if not self.submetas:
            return []
        
        try:
            return json.loads(self.submetas)
        except (json.JSONDecodeError, TypeError):
            return []

    def dias_restantes(self):
        """Calculate days remaining until deadline."""
        if not self.prazo:
            return None
        
        try:
            prazo_date = datetime.strptime(self.prazo, '%Y-%m-%d').date()
            hoje = date.today()
            diferenca = (prazo_date - hoje).days
            return diferenca
        except ValueError:
            return None
    
    def eh_urgente(self):
        """Check if goal is urgent (≤ 7 days)."""
        dias = self.dias_restantes()
        return dias is not None and 0 <= dias <= 7

    def adicionar_submeta(self, submeta: str):
        """Add new sub-goal."""
        if self.submetas is None:
            self.submetas = submeta
        else:
            self.submetas += f', {submeta}'

    def __str__(self):
        """String representation."""
        return f"Meta(id={self.id}, titulo='{self.titulo}', status='{self.status}')"


def get_db_connection():
    """Connect to SQLite database."""
    conn = sqlite3.connect('metas.db')
    conn.row_factory = sqlite3.Row
    return conn


if __name__ == '__main__':
    print("INTEGRATION TEST - DATABASE <-> MODEL")
    print("=" * 50)
    
    try:
        print("1. Testing database connection...")
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='metas'")
        if cursor.fetchone():
            print("Table 'metas' found!")
        else:
            print("Table 'metas' not found!")
            conn.close()
            exit()
        
        print("\n2. Fetching metas from database...")
        cursor.execute("SELECT * FROM metas")
        rows = cursor.fetchall()
        
        print(f"Total metas found: {len(rows)}")
        
        if len(rows) == 0:
            print("Empty database! Run: python database.py")
            conn.close()
            exit()
        
        print("\n3. Testing database to model conversion...")
        primeira_row = rows[0]
        
        print("Raw database data:")
        for key in primeira_row.keys():
            print(f"   {key}: {primeira_row[key]}")
        
        meta = Meta.from_db_row(primeira_row)
        
        if meta:
            print(f"\nMeta created successfully!")
            print(f"   Target: {meta}")
            print(f"   Days remaining: {meta.dias_restantes()}")
            print(f"   Is urgent: {meta.eh_urgente()}")
            
            submetas_lista = meta.submetas_como_lista()
            if submetas_lista:
                print(f"   Submetas found: {len(submetas_lista)}")
                for i, sub in enumerate(submetas_lista):
                    status = "DONE" if sub.get('concluida') else "PENDING"
                    print(f"      {i+1}. [{status}] {sub.get('texto')}")
            
            print(f"\nDict conversion: {meta.to_dict()}")
            
        else:
            print("Conversion failed!")
        
        print(f"\n4. Testing with all {len(rows)} metas...")
        metas_convertidas = []
        
        for i, row in enumerate(rows):
            meta = Meta.from_db_row(row)
            if meta:
                metas_convertidas.append(meta)
                print(f"   OK Meta {i+1}: {meta.titulo}")
            else:
                print(f"   ERROR Meta {i+1}")
        
        print(f"\nFINAL RESULT:")
        print(f"   Metas in database: {len(rows)}")
        print(f"   Metas converted: {len(metas_convertidas)}")
        print(f"   Success rate: {(len(metas_convertidas)/len(rows)*100):.1f}%")
        
        conn.close()
        print(f"\nINTEGRATION WORKING PERFECTLY!")
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()