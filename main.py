import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from payments.routes import router as payments_router
from payments.webhook import router as webhook_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AC Rapid Response Backend",
    version="1.0.0",
    docs_url="/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to frontend domains
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(payments_router, prefix="/api")
app.include_router(webhook_router, prefix="/api/v1/webhook", tags=["webhook"])

# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": exc.errors(), "body": exc.body})

@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

@app.get("/api/health", tags=["health"])
async def health():
    return {"status": "ok"}
