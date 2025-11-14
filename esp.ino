/*

 * CÓDIGO-BASE PARA OS LEITORES RFID (ESP-A e ESP-B)

 * * Funcionalidade:

 * 1. Conecta ao WiFi.

 * 2. Conecta ao Broker MQTT.

 * 3. Lê uma tag RFID (Exemplo usa MFRC522).

 * 4. Publica o ID da tag no tópico MQTT correto (rfid/leitor/a OU rfid/leitor/b).

 */



// --- Bibliotecas ---

#include <WiFi.h>

#include <PubSubClient.h> // Para MQTT

#include <SPI.h>            // Para o leitor MFRC522

#include <MFRC522.h>      // Para o leitor MFRC522



// -------------------------------------------------------------------

// 1. 👇 ÁREA DE CONFIGURAÇÃO OBRIGATÓRIA (MUDE AQUI) 👇

// -------------------------------------------------------------------



// --- ID DESTE LEITOR ---

// Para o ESP-A, use: "a"

// Para o ESP-B, use: "b"

const char* LEITOR_ID = "a";



// --- Configuração do WiFi ---

const char* SSID = "Taylor";

const char* WIFI_PASSWORD = "senhadohenrique";



// --- Configuração do MQTT ---

// Coloque o IP da máquina que está rodando o Docker.

// NÃO PODE SER 'localhost' ou '127.0.0.1'

const char* MQTT_SERVER_IP = "10.154.49.151"; // Exemplo

const int   MQTT_PORT = 1883;



// --- Pinos do Leitor MFRC522 (SPI) ---

// Estes são os pinos padrão do ESP32 para SPI

#define RST_PIN   22  // Pino de Reset

#define SS_PIN    21  // Pino "Slave Select" (SDA)



// -------------------------------------------------------------------

// Fim da Área de Configuração

// -------------------------------------------------------------------



// --- Variáveis Globais ---

char MQTT_TOPIC[50]; // Variável para guardar o nome do tópico (ex: "rfid/leitor/a")

unsigned long lastTagTime = 0; // Para evitar spam de leitura

const int tagCooldown = 2000; // Espera 2 segundos para ler a mesma tag



WiFiClient espClient;

PubSubClient mqttClient(espClient);

MFRC522 mfrc522(SS_PIN, RST_PIN); // Cria a instância do leitor



// --- 1. SETUP: Roda uma vez quando o ESP liga ---

void setup() {

  Serial.begin(115200);

  while (!Serial); // Espera o monitor serial

 

  // Constrói o nome do tópico MQTT dinamicamente

  sprintf(MQTT_TOPIC, "rfid/leitor/%s", LEITOR_ID);



  Serial.println("===================================");

  Serial.printf("Iniciando Leitor RFID: %s\n", LEITOR_ID);

  Serial.printf("Publicando em: %s\n", MQTT_TOPIC);

  Serial.println("===================================");



  setup_wifi();       // Conecta ao WiFi

  setup_mqtt();       // Configura o MQTT

  setup_rfid();       // Inicia o leitor RFID

}



// --- 2. LOOP: Roda continuamente ---

void loop() {

  // Se o WiFi cair, reconecta

  if (WiFi.status() != WL_CONNECTED) {

    Serial.println("WiFi desconectado. Tentando reconectar...");

    setup_wifi();

  }



  // Se o MQTT cair, reconecta

  if (!mqttClient.connected()) {

    reconnect_mqtt();

  }

 

  mqttClient.loop(); // Mantém a conexão MQTT viva

 

  read_and_publish_tag(); // Função principal de leitura

}



// --- 3. Funções Auxiliares ---



void setup_wifi() {

  Serial.print("Conectando ao WiFi: ");

  Serial.println(SSID);

  WiFi.begin(SSID, WIFI_PASSWORD);



  while (WiFi.status() != WL_CONNECTED) {

    delay(500);

    Serial.print(".");

  }



  Serial.println("\nWiFi conectado!");

  Serial.print("Endereço IP: ");

  Serial.println(WiFi.localIP());

}



void setup_mqtt() {

  mqttClient.setServer(MQTT_SERVER_IP, MQTT_PORT);

  // mqttClient.setCallback(callback); // Não precisamos receber mensagens, apenas enviar

}



void setup_rfid() {

  SPI.begin();            // Inicia o barramento SPI

  mfrc522.PCD_Init();     // Inicia o MFRC522

  Serial.println("Leitor RFID MFRC522 iniciado.");

  mfrc522.PCD_DumpVersionToSerial(); // Imprime a versão (bom para debug)

}



void reconnect_mqtt() {

  while (!mqttClient.connected()) {

    Serial.print("Conectando ao Broker MQTT...");

    // Tenta conectar

    if (mqttClient.connect("esp32_leitor_rfid")) { // ID único do cliente

      Serial.println("conectado!");

    } else {

      Serial.print("falhou, rc=");

      Serial.print(mqttClient.state());

      Serial.println(" tentando novamente em 5 segundos");

      delay(5000);

    }

  }

}



void read_and_publish_tag() {

  // Procura por novas tags

  if (!mfrc522.PICC_IsNewCardPresent()) {

    return; // Nenhuma tag, sai da função

  }



  // Seleciona uma das tags (caso haja várias)

  if (!mfrc522.PICC_ReadCardSerial()) {

    return; // Falha na leitura, sai da função

  }



  // --- Evita spam de leitura ---

  // Se a tag foi lida nos últimos 2 segundos, ignora.

  if (millis() - lastTagTime < tagCooldown) {

    mfrc522.PICC_HaltA(); // Para a leitura

    return;

  }

  lastTagTime = millis();



  // --- Converte o ID da Tag para String ---

  String tagId = "";

  for (byte i = 0; i < mfrc522.uid.size; i++) {

    tagId += String(mfrc522.uid.uidByte[i], HEX);

  }

  tagId.toUpperCase(); // Deixa em maiúsculo (ex: "A1B2C3D4")

 

  // --- Publica no MQTT ---

  Serial.print("Tag detectada: ");

  Serial.println(tagId);

 

  Serial.print("Publicando no tópico: ");

  Serial.println(MQTT_TOPIC);


  mqttClient.publish(MQTT_TOPIC, tagId.c_str());


  // Para a leitura para poder ler a próxima tag

  mfrc522.PICC_HaltA();

}