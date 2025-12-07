#!/bin/bash
TARGET=${1:-http://localhost:8000}

curl -f "${TARGET}/api/v1/health" || exit 1
