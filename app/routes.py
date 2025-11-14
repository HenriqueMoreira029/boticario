from flask import Blueprint, jsonify, request
from app.models import ControleProdutos # Importa o NOVO modelo
from app import db 
import datetime

main_bp = Blueprint('main_bp', __name__)

#
# Rota para CADASTRAR um novo produto/tag no sistema
# (Chamada pelo seu comando 'curl')
#
@main_bp.route('/products', methods=['POST'])
def create_product():
    """
    Cadastra um novo produto (granel) na tabela 'controle_produtos'.
    O 'curl' que você usou vai funcionar aqui.
    """
    data = request.get_json()
    
    # Mapeia os dados do 'curl' para as colunas da tabela
    rfid_tag = data.get('rfid_tag') # (do curl)
    name = data.get('name')         # (do curl)
    sku = data.get('sku')           # (do curl)

    # Cria o novo item do modelo
    new_item = ControleProdutos(
        id_tag = rfid_tag,      # Mapeia rfid_tag -> id_tag
        nome_item = name,       # Mapeia name -> nome_item
        lote = sku,             # Mapeia sku -> lote (melhor palpite)
        
        # Define padrões
        status = 'S', # 'S' de "Saída" (fora do estoque)
        is_in_stock = False # (Presumindo que 'envasado' ou 'saldo_logico' controlem isso)
    )
    
    try:
        db.session.add(new_item)
        db.session.commit()
        return jsonify({'message': f'Produto {new_item.nome_item} cadastrado!'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Tag RFID já existe ou erro: {str(e)}'}), 400

#
# Rota para REGISTRAR o movimento de ENTRADA ou SAÍDA
# (Chamada pelo 'logic_service')
#
@main_bp.route('/movimento', methods=['POST'])
def handle_movement():
    """
    Recebe um evento "ENTRY" ou "EXIT" do logic_service 
    e atualiza o item na tabela 'controle_produtos'.
    """
    data = request.get_json()
    
    rfid_tag = data.get('rfid_tag')
    movement_type = data.get('movement_type') # "ENTRY" ou "EXIT"

    if not rfid_tag or not movement_type:
        return jsonify({'error': 'Faltando rfid_tag ou movement_type'}), 400

    # --- Lógica de Atualização ---
    
    # 1. Encontra o produto pela tag
    item = ControleProdutos.query.filter_by(id_tag=rfid_tag).first()

    if not item:
        return jsonify({'error': f'Tag RFID {rfid_tag} não cadastrada.'}), 404

    # 2. Atualiza as colunas de data/status baseado no movimento
    try:
        if movement_type == "ENTRY":
            print(f"Registrando ENTRADA para {rfid_tag}")
            item.data_hora_entrada = datetime.datetime.utcnow()
            item.data_hora_saida = None # Limpa a data de saída
            item.status = 'E' # (Palpite: 'E' de 'Em estoque')
            
        elif movement_type == "EXIT":
            print(f"Registrando SAÍDA para {rfid_tag}")
            item.data_hora_saida = datetime.datetime.utcnow()
            item.status = 'S' # (Palpite: 'S' de 'Saiu')

        # 3. Salva as mudanças
        db.session.commit()
        
        return jsonify({
            'message': f'Movimento {movement_type} registrado!',
            'item_name': item.nome_item
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro ao salvar no banco: {str(e)}'}), 500