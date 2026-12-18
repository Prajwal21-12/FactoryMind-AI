from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import router
from app.core.runtime import runtime
from app.api.websocket import router as ws_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await runtime.start()
    yield
    await runtime.stop()

app = FastAPI(title="FactoryMind AI", version="1.0.0",
              description="Agentic smart-factory orchestration and digital twin prototype",
              lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins,
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(router, prefix="/api")
app.include_router(ws_router)

@app.get("/")
async def root():
    return {"application": settings.app_name, "status": "operational", "mode": settings.llm_provider}

@app.get("/api/health")
async def health():
    return {"status": "healthy", "application": settings.app_name, "version": "1.0.0"}
