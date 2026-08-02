ARG PYTHON_VERSION=3.11
FROM python:${PYTHON_VERSION}-slim

WORKDIR /app

# Install system deps (optional, for openpyxl / slim image)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and data
COPY app/ ./app/
COPY ml_model/ ./ml_model/
COPY data/ ./data/

EXPOSE 8888

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -fsS http://localhost:8888/_stcore/health || exit 1

CMD ["streamlit", "run", "app/main.py", \
     "--server.port=8888", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
