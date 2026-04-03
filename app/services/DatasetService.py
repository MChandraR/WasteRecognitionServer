from app.services.GoogleCloudService import GoogleCloudService
from app.services.GoogleDriveService import GoogleDriveService
import base64
import os

class DatasetService:
    def __init__(self, google_cloud_service: GoogleCloudService):
        self.google_cloud_service = google_cloud_service

    async def upload_dataset_to_drive(self, file):
        print(file)
        return await GoogleDriveService.upload_to_drive(
            credentials=self.google_cloud_service.authenticate(),
            file=file,
            folder_id=self.google_cloud_service.folder_id
        )