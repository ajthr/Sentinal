FROM python:3.14-slim

WORKDIR /app

# Install git for cloning/pushing to blog repo
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Create volume mount points
RUN mkdir -p data/database data/chromadb data/cache data/downloads logs

# Expose API port
EXPOSE 8000

# Set python path
ENV PYTHONPATH=/app

CMD ["python", "main.py"]
