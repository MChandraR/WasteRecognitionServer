from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import router
from contextlib import asynccontextmanager
import logging
from app.services.MongoDBServices import MongoDBService
from app.services.GoogleCloudService import GoogleCloudService
from app.api.error import setupErroorHandlers
from app.models.GlobalModel import GlobalModel   
from app.services.S3_service import S3Service
from dotenv import load_dotenv
import os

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
    load_dotenv()  # Load environment variables from .env file

    mongo_service = MongoDBService() 
    bucket = os.getenv("AWS_BUCKET")
    s3_service = S3Service(aws_access_key=os.getenv("AWS_ACCESS_KEY"), aws_secret_key=os.getenv("AWS_SECRET_ACCESS_KEY"), region_name=os.getenv("AWS_REGION_NAME"))
    global_model = GlobalModel(s3_service=s3_service)
    # Pastikan di dalam MongoDBService ada logic untuk connect ke DB
    app.state.google_cloud_service = GoogleCloudService(
        client_id=os.getenv("GCP_CLIENT_ID"),
        client_secret=os.getenv("GCP_CLIENT_SECRET"),
        refresh_token=os.getenv("REFRESH_TOKEN"),
        folder_id=os.getenv("DRIVE_FOLDER_ID")
    )

    app.state.s3_service = s3_service
    # SIMPAN KE STATE
    app.state.mongo_service = mongo_service 
    app.state.global_model = global_model
    
    print("MongoDB Connected!")
    
    yield  
    
    logger.info("Application shutting down: cleaning up resources (e.g., closing database connections)...")

app = FastAPI(lifespan=lifespan)

app.include_router(router)
setupErroorHandlers(app)
