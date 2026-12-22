# API Gateway

Reverse proxy and API gateway for Video Converter microservices platform.

## Features

- Single entry point for all microservices
- Request routing to appropriate service
- CORS handling
- Header management
- Error handling and logging

## Architecture

- **Framework**: FastAPI
- **Deployment**: Docker
- **Port**: 8000

## Quick Start

```bash
docker build -t api-gateway:latest .
docker run -p 8000:8000 \
  -e AUTH_SERVICE=http://auth-service:8001 \
  -e VIDEO_SERVICE=http://video-service:8002 \
  -e WEBHOOK_SERVICE=http://webhook-service:8003 \
  api-gateway:latest
```

## Routing Rules

| Path | Service |
|------|---------|
| `/api/v1/auth/*` | Auth Service (8001) |
| `/api/v1/videos/*` | Video Service (8002) |
| `/api/v1/webhooks/*` | Webhook Service (8003) |

## API Endpoints

All requests go through the gateway:

```
GET  http://localhost:8000/health
POST http://localhost:8000/api/v1/auth/signup
POST http://localhost:8000/api/v1/auth/login
POST http://localhost:8000/api/v1/videos/upload
GET  http://localhost:8000/api/v1/videos/jobs/{job_id}
```

## Environment Variables

```
AUTH_SERVICE=http://auth-service:8001
VIDEO_SERVICE=http://video-service:8002
WEBHOOK_SERVICE=http://webhook-service:8003
LOG_LEVEL=INFO
```

## Development

```bash
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

## Production Deployment

See [deployment guide](../video-converter-infrastructure/docs/DEPLOYMENT.md)

## License

MIT
