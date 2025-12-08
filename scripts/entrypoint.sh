#!/bin/bash
set -e

# Ensure directories exist
mkdir -p logs
mkdir -p data/chromadb
mkdir -p blog/content/posts

# Validating critical environment variables
if [ -z "$GOOGLE_API_KEY" ] && [ -z "$OPENAI_API_KEY" ]; then
    echo "WARNING: No LLM API Keys found. Some features may fail."
fi

# Execute the main container command
exec "$@"
