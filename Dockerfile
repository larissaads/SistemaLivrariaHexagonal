FROM python:3.12-slim

WORKDIR /code

# Instalado antes de copiar o código: enquanto o requirements.txt não mudar,
# o Docker reaproveita esta camada e o build fica rápido.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY pytest.ini .
COPY app ./app
COPY test ./test

# O fuso define que dia é "hoje" para o SystemClock.
ENV TZ=America/Sao_Paulo
ENV DATABASE_URL=sqlite:////code/data/library.db
RUN mkdir data

EXPOSE 8000

CMD ["uvicorn", "app.main:application", "--host", "0.0.0.0", "--port", "8000"]
