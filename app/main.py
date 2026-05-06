from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from app.routes.match_routes import router
import time
import logging
import os

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Resume Keyword Match API",
    description=(
        "A powerful API that compares a candidate's resume with a job description "
        "and returns a match score, matched skills, missing skills, important keywords, "
        "and improvement suggestions. Includes ATS compatibility scoring."
    ),
    version="1.0.0",
    contact={
        "name": "Resume Match API Support",
        "url": "https://rapidapi.com"
    },
    license_info={"name": "MIT"},
    docs_url="/docs",
    redoc_url="/redoc"
)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Consistent error format for RapidAPI consumers ──
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    msg = errors[0]['msg'] if errors else 'Invalid input'
    return JSONResponse(
        status_code=422,
        content={
            "error": msg.replace("Value error, ", ""),
            "code": "VALIDATION_ERROR",
            "details": [
                {
                    "field": str(e["loc"][-1]) if e.get("loc") else "unknown",
                    "message": e["msg"].replace("Value error, ", "")
                }
                for e in errors
            ]
        }
    )

# ── Request logging + X-Response-Time header ──
@app.middleware("http")
async def log_and_time(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - start) * 1000)
    response.headers["X-Response-Time"] = f"{duration_ms}ms"
    logger.info(
        f"{request.method} {request.url.path} "
        f"| status={response.status_code} "
        f"| {duration_ms}ms "
        f"| user={request.headers.get('X-RapidAPI-User', 'direct')}"
    )
    return response

# ── Rate limiting ──
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore
# ── Routes ──
app.include_router(router, prefix="/api/v1")


@app.get("/", tags=["Root"])
async def root():
    return {
        "api": "Resume Keyword Match API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
        "powered_by": "RapidAPI"
    }

@app.get("/health", tags=["Health"])
async def health_redirect():
    return {
        "status": "ok",
        "message": "Resume Keyword Match API is running",
        "version": "1.0.0",
        "api_name": "Resume Keyword Match API"
    }