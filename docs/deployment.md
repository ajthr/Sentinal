# Deployment Guide

Guide for deploying Sentinal to production environments.

## Deployment Options

1. **Docker** - Containerized deployment (recommended)
2. **Cloud VMs** - AWS EC2, Azure VM, GCP Compute Engine
3. **Platform as a Service** - Heroku, Railway, Render
4. **Kubernetes** - For large-scale deployments

## Docker Deployment

### Create Dockerfile

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create necessary directories
RUN mkdir -p data logs blog

# Expose port
EXPOSE 8000

# Run application
CMD ["python", "main.py"]
```

### Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  sentinal:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
      - ARXIV_CATEGORIES=cs.AI,cs.LG
      - LOG_LEVEL=INFO
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./blog:/app/blog
    restart: unless-stopped
```

### Build and Run

```bash
# Build image
docker build -t sentinal:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -e GOOGLE_API_KEY=your_key \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  --name sentinal \
  sentinal:latest

# Or use docker-compose
docker-compose up -d
```

## Cloud Deployments

### AWS EC2

**Step 1: Launch Instance**
```bash
# Launch EC2 instance (Ubuntu 22.04, t3.medium)
# Configure security group: Allow port 8000
```

**Step 2: SSH and Setup**
```bash
ssh -i your-key.pem ubuntu@ec2-instance-ip

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Clone repository
git clone https://github.com/yourusername/sentinal.git
cd sentinal

# Set environment variables
echo "GOOGLE_API_KEY=your_key" > .env

# Run with Docker
docker-compose up -d
```

**Step 3: Configure Reverse Proxy (Nginx)**

```nginx
# /etc/nginx/sites-available/sentinal
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/sentinal /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Azure VM

```bash
# Create VM
az vm create \
  --resource-group sentinal-rg \
  --name sentinal-vm \
  --image UbuntuLTS \
  --size Standard_B2s \
  --admin-username azureuser \
  --generate-ssh-keys

# Open port 8000
az vm open-port --port 8000 --resource-group sentinal-rg --name sentinal-vm

# SSH and setup (similar to AWS)
ssh azureuser@vm-public-ip
```

### Google Cloud Platform

```bash
# Create instance
gcloud compute instances create sentinal-instance \
  --image-family=ubuntu-2204-lts \
  --image-project=ubuntu-os-cloud \
  --machine-type=e2-medium \
  --zone=us-central1-a

# SSH
gcloud compute ssh sentinal-instance --zone=us-central1-a

# Setup (similar to AWS)
```

## Platform as a Service

### Heroku

```bash
# Install Heroku CLI
brew install heroku/brew/heroku

# Login
heroku login

# Create app
heroku create sentinal-app

# Set environment variables
heroku config:set GOOGLE_API_KEY=your_key

# Create Procfile
echo "web: python main.py" > Procfile

# Deploy
git push heroku main
```

### Railway

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Initialize
railway init

# Deploy
railway up
```

## Environment Configuration

### Production Environment Variables

```env
# Production .env
GOOGLE_API_KEY=your_production_key

# Database
CHROMA_DB_PATH=/data/chroma_db

# Logging
LOG_LEVEL=WARNING
LOG_FILE=/logs/sentinal.log

# Performance
MAX_PAPERS_PER_RUN=50
CHUNK_SIZE=512

# Security
CORS_ORIGINS=https://yourdomain.com
```

### Secrets Management

**AWS Secrets Manager**:
```python
import boto3

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return response['SecretString']

GOOGLE_API_KEY = get_secret('sentinal/google-api-key')
```

**Azure Key Vault**:
```python
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential

client = SecretClient(
    vault_url="https://your-vault.vault.azure.net/",
    credential=DefaultAzureCredential()
)

GOOGLE_API_KEY = client.get_secret("google-api-key").value
```

## Monitoring

### Health Checks

```python
# Add to main.py
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": check_database_health(),
        "scheduler": scheduler.running
    }
```

### Logging

**Centralized Logging (CloudWatch)**:
```python
import watchtower
import logging

logger = logging.getLogger(__name__)
logger.addHandler(watchtower.CloudWatchLogHandler())
```

### Error Tracking (Sentry)**:
```python
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=1.0
)
```

## Backup Strategy

### Database Backups

```bash
# Automated backup script
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup ChromaDB
tar -czf $BACKUP_DIR/chroma_$DATE.tar.gz data/chroma_db

# Backup logs
tar -czf $BACKUP_DIR/logs_$DATE.tar.gz logs/

# Upload to S3
aws s3 cp $BACKUP_DIR/chroma_$DATE.tar.gz s3://sentinal-backups/

# Cleanup old backups (keep last 7 days)
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

**Cron Schedule**:
```bash
# Run daily at 3 AM
0 3 * * * /path/to/backup.sh
```

## Scaling Considerations

### Horizontal Scaling

Use load balancer with multiple instances:

```yaml
# docker-compose-scaled.yml
version: '3.8'

services:
  sentinal:
    build: .
    environment:
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
    volumes:
      - shared-data:/app/data
    deploy:
      replicas: 3
  
  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    depends_on:
      - sentinal
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf

volumes:
  shared-data:
```

### Database Optimization

For large-scale deployments, migrate to production vector DB:

```python
# Use Pinecone instead of ChromaDB
import pinecone

pinecone.init(api_key="your-key")
index = pinecone.Index("sentinal")

# Or Weaviate
import weaviate

client = weaviate.Client("http://localhost:8080")
```

## SSL/TLS Configuration

### Let's Encrypt (Certbot)

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com

# Auto-renewal
sudo certbot renew --dry-run
```

## Performance Optimization

### Redis Caching

```python
import redis

cache = redis.Redis(host='localhost', port=6379)

def get_cached_response(query):
    cached = cache.get(query)
    if cached:
        return cached
    
    # Generate response
    response = generate_response(query)
    
    # Cache for 1 hour
    cache.setex(query, 3600, response)
    return response
```

### CDN for Static Assets

Use CloudFront or Cloudflare for Hugo blog:

```toml
# config.toml
baseURL = "https://d1234567.cloudfront.net/"
```

## Security Checklist

- [ ] Use HTTPS/TLS in production
- [ ] Store API keys in secrets manager
- [ ] Implement rate limiting
- [ ] Enable CORS restrictions
- [ ] Regular security updates
- [ ] Firewall configuration
- [ ] Disable debug mode
- [ ] Implement authentication (future)

---

**Next**: Contribute to Sentinal with the [Development Guide](development.md).
