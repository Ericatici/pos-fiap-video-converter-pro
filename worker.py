from app.celery_app import celery_app
from app.core.logging import logger

if __name__ == "__main__":
    logger.info("Starting Celery worker...")
    celery_app.start(argv=["worker", "--loglevel=info", "--concurrency=4"])
