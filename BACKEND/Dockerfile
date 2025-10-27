FROM python:3.11-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr tesseract-ocr-spa libgl1 libglib2.0-0 curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Note: Model will be downloaded on first use

COPY . .
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD exec uvicorn index:app --host 0.0.0.0 --port ${PORT:-8080}
