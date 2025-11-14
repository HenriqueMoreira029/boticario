from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os

# Instância do banco de dados
db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    CORS(app)

    # Configura a URI do banco lendo as variáveis de ambiente
    # que virão do docker-compose.yml
    db_user = os.getenv('DB_USER')
    db_pass = os.getenv('DB_PASSWORD')
    db_host = os.getenv('DB_HOST') # Será 'proxy', não o IP do Google
    db_port = os.getenv('DB_PORT') # Será 5432
    db_name = os.getenv('DB_NAME')

    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Inicializa o banco com o app
    db.init_app(app)

    # Importa e registra as rotas
    from app.routes import main_bp
    app.register_blueprint(main_bp)

    return app