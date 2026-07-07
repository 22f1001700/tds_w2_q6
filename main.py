from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from collections import deque
import time
import uuid

# ----------------------------------------------------
# FastAPI App
# ----------------------------------------------------
app = FastAPI()

# ----------------------------------------------------
# Replace this with YOUR IITM email
# ----------------------------------------------------
EMAIL = "22f1001700@ds.study.iitm.ac.in"

# ----------------------------------------------------
# Startup time
# ----------------------------------------------------
START_TIME = time.time()

# ----------------------------------------------------
# Prometheus Counter
# This counter automatically exposes:
# http_requests_total
# ----------------------------------------------------
REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP requests received"
)

# ----------------------------------------------------
# Store recent logs in memory
# ----------------------------------------------------
logs = deque(maxlen=1000)


# ----------------------------------------------------
# Middleware
# Runs for EVERY request
# ----------------------------------------------------
@app.middleware("http")
async def request_logger(request: Request, call_next):

    # Increment Prometheus counter
    REQUEST_COUNTER.inc()

    # Generate unique request ID
    request_id = str(uuid.uuid4())

    # Process request
    response = await call_next(request)

    # Store structured log
    log_entry = {
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id
    }

    logs.append(log_entry)

    return response


# ----------------------------------------------------
# /work
# ----------------------------------------------------
@app.get("/work")
def work(n: int):

    # Simulate doing n units of work
    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n
    }


# ----------------------------------------------------
# /metrics
# ----------------------------------------------------
@app.get("/metrics")
def metrics():

    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


# ----------------------------------------------------
# /healthz
# ----------------------------------------------------
@app.get("/healthz")
def health():

    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


# ----------------------------------------------------
# /logs/tail
# ----------------------------------------------------
@app.get("/logs/tail")
def tail(limit: int = 10):

    limit = max(0, limit)

    return list(logs)[-limit:]


# ----------------------------------------------------
# Root endpoint (optional)
# ----------------------------------------------------
@app.get("/")
def root():
    return {
        "message": "Production Observability Assignment",
        "email": EMAIL
    }