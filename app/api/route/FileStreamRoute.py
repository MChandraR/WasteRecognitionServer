from fastapi import Request
from fastapi import Depends
from fastapi import UploadFile, File
from fastapi.routing import APIRouter
from httpcore import request
from app.controller.FileStreamController import FileStreamController
from app.services.GoogleCloudService import GoogleCloudService
from app.services.DatasetService import DatasetService
from app.core.dependencies import getDatasetService
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer(auto_error=False)

def FileStreamRoute(router: APIRouter): 
    @router.post("/api/dataset")
    async def upload_test(file: UploadFile = File, auth: HTTPAuthorizationCredentials = Depends(bearer), datasetService: DatasetService = Depends(getDatasetService)):
        return {"message": "File received", "filename": file.filename, "content_type": file.content_type, "auth": auth.credentials}
        return await FileStreamController.upload_file(auth=auth, uploadFile=file, datasetService=datasetService)