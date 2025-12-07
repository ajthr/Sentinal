# API Reference

Complete API documentation for Sentinal's REST endpoints.

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Currently, the API does not require authentication. For production deployments, implement API key authentication.

## Endpoints

### Chat

#### POST /api/v1/chat

Send a chat message and receive a grounded response.

**Request Body**:
```json
{
  "message": "string (required)",
  "conversation_id": "string (optional)",
  "max_tokens": "integer (optional, default: 1024)"
}
```

**Response**:
```json
{
  "response": "string",
  "citations": [
    {
      "paper_id": "string",
      "title": "string",
      "authors": ["string"],
      "relevance": "float"
    }
  ],
  "conversation_id": "string",
  "timestamp": "string (ISO 8601)"
}
```

**Example**:
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Explain the transformer architecture",
    "max_tokens": 500
  }'
```

**Response**:
```json
{
  "response": "The transformer architecture is a neural network design...",
  "citations": [
    {
      "paper_id": "1706.03762",
      "title": "Attention Is All You Need",
      "authors": ["Vaswani et al."],
      "relevance": 0.95
    }
  ],
  "conversation_id": "chat-abc123",
  "timestamp": "2024-12-08T05:30:00Z"
}
```

### Papers

#### GET /api/v1/papers

Search for papers in the database.

**Query Parameters**:
- `q` (string, optional) - Search query
- `category` (string, optional) - ArXiv category filter
- `limit` (integer, optional, default: 10) - Number of results
- `offset` (integer, optional, default: 0) - Pagination offset

**Response**:
```json
{
  "papers": [
    {
      "paper_id": "string",
      "title": "string",
      "authors": ["string"],
      "abstract": "string",
      "categories": ["string"],
      "published_date": "string",
      "arxiv_url": "string"
    }
  ],
  "total": "integer",
  "limit": "integer",
  "offset": "integer"
}
```

**Example**:
```bash
curl "http://localhost:8000/api/v1/papers?q=transformers&limit=5"
```

#### GET /api/v1/papers/{paper_id}

Get details for a specific paper.

**Path Parameters**:
- `paper_id` (string) - ArXiv paper ID

**Response**:
```json
{
  "paper_id": "string",
  "title": "string",
  "authors": ["string"],
  "abstract": "string",
  "full_text": "string",
  "categories": ["string"],
  "published_date": "string",
  "arxiv_url": "string",
  "pdf_url": "string"
}
```

### Blog Generation

#### POST /api/v1/generate-blog

Trigger blog post generation.

**Request Body**:
```json
{
  "topic": "string (optional)",
  "paper_id": "string (optional)",
  "max_tokens": "integer (optional, default: 2048)",
  "auto_publish": "boolean (optional, default: false)"
}
```

**Response**:
```json
{
  "status": "success",
  "blog_post": {
    "title": "string",
    "slug": "string",
    "content": "string",
    "quality_score": "float",
    "word_count": "integer",
    "published": "boolean"
  },
  "message": "string"
}
```

**Example**:
```bash
curl -X POST http://localhost:8000/api/v1/generate-blog \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Recent advances in vision transformers",
    "max_tokens": 2048
  }'
```

### System

#### GET /api/v1/health

Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "database": "connected",
  "scheduler": "running"
}
```

#### GET /api/v1/stats

Get system statistics.

**Response**:
```json
{
  "total_papers": "integer",
  "total_chunks": "integer",
  "total_blog_posts": "integer",
  "last_ingestion": "string (ISO 8601)",
  "database_size_mb": "float"
}
```

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request

```json
{
  "error": "Bad Request",
  "message": "Invalid request parameters",
  "details": {
    "field": "error description"
  }
}
```

### 404 Not Found

```json
{
  "error": "Not Found",
  "message": "Resource not found"
}
```

### 500 Internal Server Error

```json
{
  "error": "Internal Server Error",
  "message": "An unexpected error occurred",
  "details": "error details (in development mode)"
}
```

## Response Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 404 | Not Found |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

## Rate Limiting

Currently no rate limiting is enforced. For production, implement rate limiting:

```python
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/v1/chat")
@limiter.limit("10/minute")
async def chat_endpoint():
    # ...
```

## WebSocket Support (Future)

For real-time chat, WebSocket support planned:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/chat');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Response:', data.response);
};

ws.send(JSON.stringify({
  message: "What is self-attention?"
}));
```

## Python Client Example

```python
import requests

class SentinalClient:
    def __init__(self, base_url="http://localhost:8000/api/v1"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def chat(self, message, conversation_id=None):
        response = self.session.post(
            f"{self.base_url}/chat",
            json={
                "message": message,
                "conversation_id": conversation_id
            }
        )
        return response.json()
    
    def search_papers(self, query, limit=10):
        response = self.session.get(
            f"{self.base_url}/papers",
            params={"q": query, "limit": limit}
        )
        return response.json()
    
    def get_paper(self, paper_id):
        response = self.session.get(
            f"{self.base_url}/papers/{paper_id}"
        )
        return response.json()

# Usage
client = SentinalClient()
result = client.chat("Explain transformers")
print(result['response'])
```

## JavaScript Client Example

```javascript
class SentinalClient {
  constructor(baseURL = 'http://localhost:8000/api/v1') {
    this.baseURL = baseURL;
  }
  
  async chat(message, conversationId = null) {
    const response = await fetch(`${this.baseURL}/chat`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        message,
        conversation_id: conversationId
      })
    });
    return response.json();
  }
  
  async searchPapers(query, limit = 10) {
    const url = new URL(`${this.baseURL}/papers`);
    url.searchParams.set('q', query);
    url.searchParams.set('limit', limit);
    
    const response = await fetch(url);
    return response.json();
  }
}

// Usage
const client = new SentinalClient();
const result = await client.chat('What are transformers?');
console.log(result.response);
```

---

**Next**: Deploy Sentinal with the [Deployment Guide](deployment.md).
