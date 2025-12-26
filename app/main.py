from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import router
from app.core.container import init_container
from contextlib import asynccontextmanager
import logging


app = FastAPI(title="Federated Learning Server")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting up: initializing resources (e.g., database connections)...")
    init_container()
    
    yield  
    
    logger.info("Application shutting down: cleaning up resources (e.g., closing database connections)...")

app = FastAPI(lifespan=lifespan)

app.include_router(router)

