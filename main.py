from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
from contextlib import asynccontextmanager

import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Service URLs
AUTH_SERVICE = "http://auth-service:8001"
VIDEO_SERVICE = "http://video-service:8002"
WEBHOOK_SERVICE = "http://webhook-service:8003"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifespan events"""
    logger.info("API Gateway starting up...")
    yield
    logger.info("API Gateway shutting down...")


app = FastAPI(
    title="Video Converter API Gateway",
    description="API Gateway for Video Converter Microservices",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def forward_request(
    method: str,
    path: str,
    headers: dict,
    body: bytes = None,
    query_params: dict = None,
) -> dict:
    """Forward request to appropriate microservice"""
    
    # Determine service based on path
    if path.startswith("/api/v1/auth"):
        service_url = AUTH_SERVICE
    elif path.startswith("/api/v1/videos"):
        service_url = VIDEO_SERVICE
    elif path.startswith("/api/v1/webhooks"):
        service_url = WEBHOOK_SERVICE
    else:
        raise HTTPException(status_code=404, detail="Service not found")
    
    # Remove hop-by-hop headers
    headers_copy = {k: v for k, v in headers.items() if k.lower() not in [
        "host", "connection", "keep-alive", "transfer-encoding", "upgrade"
    ]}
    
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            url = f"{service_url}{path}"
            
            if method == "GET":
                response = await client.get(url, headers=headers_copy, params=query_params)
            elif method == "POST":
                response = await client.post(url, headers=headers_copy, content=body, params=query_params)
            elif method == "PUT":
                response = await client.put(url, headers=headers_copy, content=body)
            elif method == "DELETE":
                response = await client.delete(url, headers=headers_copy)
            elif method == "PATCH":
                response = await client.patch(url, headers=headers_copy, content=body)
            else:
                raise HTTPException(status_code=405, detail="Method not allowed")
            
            logger.info(f"{method} {path} -> {response.status_code}")
            
            return {
                "status_code": response.status_code,
                "content": response.content,
                "headers": dict(response.headers),
            }
    
    except httpx.ConnectError as e:
        logger.error(f"Service connection error: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")
    except Exception as e:
        logger.error(f"Gateway error: {e}")
        raise HTTPException(status_code=502, detail="Bad gateway")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "api-gateway"}


# Auth routes - proxy
@app.post("/api/v1/auth/signup")
@app.post("/api/v1/auth/login")
@app.post("/api/v1/auth/refresh")
@app.get("/api/v1/auth/me")
@app.post("/api/v1/auth/verify")
async def auth_routes(request: Request):
    """Proxy auth requests"""
    body = await request.body()
    result = await forward_request(
        request.method,
        request.url.path,
        dict(request.headers),
        body,
        dict(request.query_params),
    )
    return JSONResponse(
        status_code=result["status_code"],
        content=eval(result["content"]),
    )


# Video routes - proxy
@app.post("/api/v1/videos/upload")
@app.get("/api/v1/videos/jobs/{job_id}")
@app.get("/api/v1/videos/")
@app.delete("/api/v1/videos/jobs/{job_id}")
async def video_routes(request: Request):
    """Proxy video requests"""
    body = await request.body()
    result = await forward_request(
        request.method,
        request.url.path,
        dict(request.headers),
        body,
        dict(request.query_params),
    )
    return JSONResponse(
        status_code=result["status_code"],
        content=eval(result["content"]),
    )


# Webhook routes - proxy
@app.post("/api/v1/webhooks/deliveries")
@app.get("/api/v1/webhooks/deliveries/{delivery_id}")
@app.post("/api/v1/webhooks/deliveries/{delivery_id}/retry")
@app.get("/api/v1/webhooks/jobs/{job_id}/deliveries")
async def webhook_routes(request: Request):
    """Proxy webhook requests"""
    body = await request.body()
    result = await forward_request(
        request.method,
        request.url.path,
        dict(request.headers),
        body,
        dict(request.query_params),
    )
    return JSONResponse(
        status_code=result["status_code"],
        content=eval(result["content"]),
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
