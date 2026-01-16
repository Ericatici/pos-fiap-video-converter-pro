# Worker Service

Asynchronous video processing worker using Celery for Video Converter platform.

## Features

- FFmpeg-based video transcoding
- Multiple resolution support (480p, 720p, 1080p)
- Quality configuration (low/medium/high)
- Thumbnail generation
- Horizontal scaling (multiple workers)
- Task retry with backoff

## Architecture

- **Framework**: Celery
- **Message Broker**: Redis
- **Video Processing**: FFmpeg
- **Deployment**: Docker
- **Scalability**: Multiple worker replicas

## Quick Start

```bash
docker build -t worker-service:latest .
docker run \
  -e REDIS_URL=redis://localhost:6379/0 \
  -e WEBHOOK_SERVICE_URL=http://webhook-service:8003 \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/processed:/app/processed \
  worker-service:latest
```

## Environment Variables

```
REDIS_URL=redis://localhost:6379/0
WEBHOOK_SERVICE_URL=http://webhook-service:8003
ENVIRONMENT=development
LOG_LEVEL=INFO
```

## Tasks

### process_video_task
Processes video into multiple resolutions with specified quality.

**Parameters:**
- `job_id` (int) - Video job ID
- `video_path` (str) - Path to uploaded video
- `quality` (str) - low|medium|high
- `resolutions` (list) - ["480p", "720p", "1080p"]

**Example:**
```python
from app.tasks import process_video_task

process_video_task.delay(
    job_id=1,
    video_path="/uploads/video_123.mp4",
    quality="medium",
    resolutions=["480p", "720p", "1080p"]
)
```

### send_webhook_task
Sends webhook delivery notification.

**Parameters:**
- `delivery_id` (int) - WebhookDelivery ID

## Development

```bash
pip install -r requirements.txt
python worker.py
```

## Production Scaling

```bash
# Run multiple worker instances
docker-compose up -d --scale worker-service=4
```

## Production Deployment

See [deployment guide](../video-converter-infrastructure/docs/DEPLOYMENT.md)

## License

MIT
