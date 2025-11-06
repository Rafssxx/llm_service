FROM python:3.12-slim

# Instalar Java + dependências básicas
RUN apt-get update && apt-get install -y \
    openjdk-21-jre-headless \
    curl \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

EXPOSE 5015

COPY requirements.txt .

# Instalar dependências do projeto
RUN pip install --no-cache-dir -r requirements.txt

# Copiar o código da aplicação
COPY . .

# Rodar FastAPI com Uvicorn
CMD bash -c "\
    uvicorn app.main:app --host 0.0.0.0 --port 5015 --reload \
"