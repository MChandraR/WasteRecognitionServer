from fastapi import UploadFile, File
from app.services.GoogleDriveService import GoogleDriveService
from app.services.DatasetService import DatasetService
from app.core.auth import verify_jwt_access_token
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer()

class FileStreamController:
    @staticmethod
    async def upload_file(auth:HTTPAuthorizationCredentials, uploadFile: UploadFile, datasetService: DatasetService):
        verify_jwt_access_token(auth)
        try:
            result = await datasetService.upload_dataset_to_drive(uploadFile)
            return {"message": "File uploaded successfully", "result": result}
        except Exception as e:
            raise Exception(f"Failed to upload file: {str(e)}")
