FROM docker.io/library/python:3.15-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

# Sengaja memakai server pengembangan Flask (debug=True) - bagian dari miskonfigurasi.
CMD ["python", "app.py"]
