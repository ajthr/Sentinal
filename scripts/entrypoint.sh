#!/bin/bash
set -e

# Ensure logging directory exists
mkdir -p logs

# Validating critical environment variables
if [ -z "$GOOGLE_API_KEY" ] && [ -z "$OPENAI_API_KEY" ]; then
    echo "WARNING: No LLM API Keys found. Some features may fail."
fi

# Execute the main container command
exec "$@"
