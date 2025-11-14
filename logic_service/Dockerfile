# Usa a mesma imagem base do Python
FROM python:3.11-slim

WORKDIR /app

# Instala as dependências (paho-mqtt e requests)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o script da lógica
COPY logic.py .

# Comando para iniciar o script
CMD ["python", "logic.py"]