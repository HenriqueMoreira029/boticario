from app import db
from sqlalchemy.sql import func # Precisamos disso para o default=CURRENT_TIMESTAMP

# Esta classe MAPEIA a tabela 'controle_produtos' que JÁ EXISTE no seu banco.
class ControleProdutos(db.Model):
    
    # Diz ao SQLAlchemy o nome exato da tabela no banco
    __tablename__ = 'controle_produtos'

    # --- Mapeamento de Colunas ---
    
    # (PK) id_granel | integer
    id_granel = db.Column(db.Integer, primary_key=True)
    
    # nome_item | character varying(100)
    nome_item = db.Column(db.String(100), nullable=False)
    
    # lote | character varying(50)
    lote = db.Column(db.String(50))
    
    # peso | numeric(10,2)
    peso = db.Column(db.Numeric(10, 2))
    
    # liberado_sistema | boolean | default false
    liberado_sistema = db.Column(db.Boolean, default=False)
    
    # status | character(1)
    status = db.Column(db.String(1)) # Usamos String(1) para 'char'
    
    # data_hora_entrada | timestamp | default CURRENT_TIMESTAMP
    data_hora_entrada = db.Column(db.DateTime, server_default=func.now())
    
    # data_validade | date
    data_validade = db.Column(db.Date)
    
    # numero_minion | integer
    numero_minion = db.Column(db.Integer)
    
    # cor | character varying(20)
    cor = db.Column(db.String(20))
    
    # saldo_logico | boolean | default false
    saldo_logico = db.Column(db.Boolean, default=False)
    
    # linha_envase | character varying(50)
    linha_envase = db.Column(db.String(50))
    
    # envasado | boolean | default false
    envasado = db.Column(db.Boolean, default=False)
    
    # data_hora_saida | timestamp
    data_hora_saida = db.Column(db.DateTime, nullable=True) # Permite nulo
    
    # data_proxima_revalidacao | date
    data_proxima_revalidacao = db.Column(db.Date)
    
    # revalidado | boolean | default false
    revalidado = db.Column(db.Boolean, default=False)
    
    # id_tag | character varying(10)
    # Este é o campo-chave para nós!
    id_tag = db.Column(db.String(10), unique=True) # Adicionei unique=True

    def __repr__(self):
        return f'<ControleProdutos {self.nome_item} (Tag: {self.id_tag})>'