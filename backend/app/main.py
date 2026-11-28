import json
import logging
import os
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from . import models  # noqa: F401 - registers SQLAlchemy models
from .database import Base, SessionLocal, engine
from .bootstrap import ensure_bootstrap_admin
from .routers import agent, auth, work_items

class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {"level": record.levelname, "message": record.getMessage(), "logger": record.name}
        for key in ("request_id", "method", "path", "status", "duration_ms"):
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        return json.dumps(payload, ensure_ascii=True)

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
root_logger = logging.getLogger()
root_logger.handlers = [handler]
root_logger.setLevel(logging.INFO)
logger = logging.getLogger("ops_platform")
REQUESTS = Counter("ops_http_requests_total", "HTTP requests", ["method", "path", "status"])

@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    bootstrap_email = os.getenv("BOOTSTRAP_ADMIN_EMAIL", "").strip()
    bootstrap_password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD", "")
    if bootstrap_email or bootstrap_password:
        if not bootstrap_email or not bootstrap_password:
            raise RuntimeError("Set both BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD")
        db = SessionLocal()
        try:
            ensure_bootstrap_admin(db, bootstrap_email, bootstrap_password)
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()
    yield

app = FastAPI(title="Enterprise Operations Platform", version="0.1.0", description="Portfolio prototype with human-reviewed AI triage.", lifespan=lifespan)
origins = [item.strip() for item in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:8080").split(",") if item.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False, allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["Authorization", "Content-Type"])

@app.middleware("http")
async def observe_requests(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
    route = request.scope.get("route")
    path = getattr(route, "path", request.url.path)
    REQUESTS.labels(request.method, path, str(response.status_code)).inc()
    logger.info("request_complete", extra={"request_id": request.headers.get("x-request-id", "-"), "method": request.method, "path": path, "status": response.status_code, "duration_ms": elapsed_ms})
    return response

app.include_router(auth.router)
app.include_router(work_items.router)
app.include_router(agent.router)

@app.get("/healthz", tags=["operations"])
def health():
    return {"status": "ok"}

@app.get("/metrics", tags=["operations"])
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
