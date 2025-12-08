#!/bin/bash
set -e

echo "Deploying Sentinal..."

# Pull latest changes
git pull origin main

# Rebuild containers
docker-compose build

# Restart services
docker-compose up -d --remove-orphans

# Verify
docker-compose ps
echo "Deployment successful!"
