FROM python:3.8-slim-buster
WORKDIR /app

# Dependências antes do código: a camada do pip só é refeita quando o requirements muda
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app
CMD ["gunicorn", "--workers", "1", "--bind", "0.0.0.0:8000", "humangov:app"]
