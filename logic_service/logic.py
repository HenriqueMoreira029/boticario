import paho.mqtt.client as mqtt
import requests
import time
import os

# --- Configuração ---
# O nome do serviço 'mqtt_broker' do docker-compose.yml
MQTT_BROKER_HOST = "mqtt_broker"
MQTT_PORT = 1883
TOPIC_LEITOR_A = "rfid/leitor/a"
TOPIC_LEITOR_B = "rfid/leitor/b"

# O nome do serviço 'api' do docker-compose.yml
FLASK_API_URL = "http://api:5000/movimento"

# Tempo em segundos para esperar o segundo scan
TIMEOUT_SECONDS = 60

# Dicionário para guardar tags que estão "em trânsito"
tags_pendentes = {}

# --- Funções ---

def on_connect(client, userdata, flags, rc):
    """Chamado quando nos conectamos ao broker."""
    print(f"Conectado ao broker MQTT com código: {rc}")
    # Assina os dois tópicos dos leitores
    client.subscribe(TOPIC_LEITOR_A)
    client.subscribe(TOPIC_LEITOR_B)
    print(f"Assinando tópicos: {TOPIC_LEITOR_A}, {TOPIC_LEITOR_B}")

def on_message(client, userdata, msg):
    """Chamado quando uma mensagem chega de um tópico."""
    
    # Pega o ID da tag (ex: 'ABCDE')
    rfid_tag = msg.payload.decode('utf-8')
    leitor = msg.topic
    
    print(f"Recebido: Tag '{rfid_tag}' no Leitor '{leitor}'")

    # Limpa tags antigas (que expiraram o tempo de 1 min)
    limpar_tags_expiradas()

    if rfid_tag in tags_pendentes:
        # A tag já foi lida uma vez. Esta é a segunda leitura.
        evento = tags_pendentes[rfid_tag]
        
        # Checa se o tempo expirou (ignora se for o caso)
        if (time.time() - evento['timestamp']) > TIMEOUT_SECONDS:
            print(f"Tag '{rfid_tag}' expirou. Tratando como novo evento.")
            # Se expirou, trata como um novo primeiro scan (cai no 'else' abaixo)
            registrar_primeiro_scan(rfid_tag, leitor)
            return

        # Lógica de direção (dentro do tempo)
        if leitor == TOPIC_LEITOR_B and evento['direction'] == 'ENTRADA':
            # Sucesso: A -> B (Entrada)
            print(f"SUCESSO: Tag '{rfid_tag}' ENTROU no estoque.")
            enviar_para_api(rfid_tag, "ENTRY")
            del tags_pendentes[rfid_tag]
            
        elif leitor == TOPIC_LEITOR_A and evento['direction'] == 'SAIDA':
            # Sucesso: B -> A (Saída)
            print(f"SUCESSO: Tag '{rfid_tag}' SAIU do estoque.")
            enviar_para_api(rfid_tag, "EXIT")
            del tags_pendentes[rfid_tag]
            
        else:
            # Ex: Passou em A e depois em A de novo. Ignora.
            print(f"Tag '{rfid_tag}' lida no mesmo leitor. Ignorando.")

    else:
        # Esta é a primeira leitura da tag. Registra para esperar.
        registrar_primeiro_scan(rfid_tag, leitor)

def registrar_primeiro_scan(rfid_tag, leitor):
    """Registra a primeira passagem de uma tag."""
    if leitor == TOPIC_LEITOR_A:
        # Passou no A primeiro, então é uma possível ENTRADA
        tags_pendentes[rfid_tag] = {'direction': 'ENTRADA', 'timestamp': time.time()}
        print(f"Tag '{rfid_tag}' pendente para ENTRADA. Aguardando leitor B...")
        
    elif leitor == TOPIC_LEITOR_B:
        # Passou no B primeiro, então é uma possível SAÍDA
        tags_pendentes[rfid_tag] = {'direction': 'SAIDA', 'timestamp': time.time()}
        print(f"Tag '{rfid_tag}' pendente para SAÍDA. Aguardando leitor A...")

def limpar_tags_expiradas():
    """Remove tags do dicionário que já passaram de 1 minuto."""
    agora = time.time()
    tags_para_remover = [
        tag for tag, data in tags_pendentes.items() 
        if (agora - data['timestamp']) > TIMEOUT_SECONDS
    ]
    for tag in tags_para_remover:
        print(f"Tag '{tag}' expirou. Removendo da lista de espera.")
        del tags_pendentes[tag]

def enviar_para_api(rfid_tag, movement_type):
    """Envia o evento confirmado para a API Flask."""
    payload = {
        'rfid_tag': rfid_tag,
        'movement_type': movement_type
    }
    try:
        # A API está no endereço 'http://api:5000'
        # 'api' é o nome do serviço no docker-compose
        response = requests.post(FLASK_API_URL, json=payload)
        
        if response.status_code == 200 or response.status_code == 201:
            print(f"API reportou sucesso para tag '{rfid_tag}': {response.json()}")
        else:
            print(f"ERRO: API reportou falha: {response.status_code} - {response.text}")
            
    except requests.exceptions.ConnectionError as e:
        print(f"ERRO: Não foi possível conectar à API Flask em '{FLASK_API_URL}'.")
        print(f"Detalhe: {e}")

# --- Loop Principal ---
if __name__ == "__main__":
    print("Iniciando Logic Service...")
    
    # Damos um tempo para o broker MQTT iniciar primeiro
    time.sleep(10) 
    
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(MQTT_BROKER_HOST, MQTT_PORT, 60)
        client.loop_forever()
    except ConnectionRefusedError:
        print(f"Não foi possível conectar ao broker em '{MQTT_BROKER_HOST}'. Saindo.")
    except Exception as e:
        print(f"Um erro ocorreu: {e}")