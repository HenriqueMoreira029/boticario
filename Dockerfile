FROM python:3.11-slim

# Define o diretório de trabalho DENTRO do contêiner
WORKDIR /app

# Copia o arquivo de dependências primeiro (para cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo o código do seu projeto (o . no 'COPY . .')
# para dentro do /app (o 'WORKDIR')
COPY . .

# Comando que será executado quando o contêiner iniciar
# Executa /app/app/main.py
CMD ["python", "-m", "app.main"]