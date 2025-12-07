# Test Suite Documentation

## Overview
Sentinal uses `pytest` for testing. The suite covers unit tests for core components and integration tests for major workflows.

## Prerequisites
Install development dependencies:
```bash
pip install -r requirements-dev.txt
```

## Running Tests
Run all tests:
```bash
pytest
```

Run specific category:
```bash
pytest tests/unit
pytest tests/integration
```

Generate coverage report:
```bash
pytest --cov=src --cov-report=html
```

## Test Structure
- `tests/unit/`: Isolated tests for individual modules (RAG, Utils, Core)
- `tests/integration/`: End-to-end flow tests (Ingestion)
- `tests/conftest.py`: Shared fixtures (Mock settings, sample data)

## Writing Tests
1. Use the `mock_settings` fixture to isolate from real config.
2. Use `tmp_path` for file system operations.
3. Mock external APIs (ArXiv, Gemini) using `mocker`.

## CI/CD
Tests are configured to run on every PR. Ensure 60% coverage minimum.
