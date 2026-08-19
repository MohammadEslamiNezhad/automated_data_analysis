FROM docker.arvancloud.ir/python:3.11-slim

WORKDIR /app

COPY requirements.txt ./requirements.txt

RUN pip install -i https://mirror-pypi.runflare.com/simple --upgrade pip && pip install --no-cache-dir -r requirements.txt -i https://mirror-pypi.runflare.com/simple

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
