
class FileStreamController:
    @staticmethod
    async def upload_file(request):
        try:
            google_cloud_service = request.app.state.google_cloud_service
            result =  google_cloud_service.upload_to_drive("app/IMG_3771.jpeg", "Hello, World!")
            return {"message": "File uploaded successfully"}
        except Exception as e:
            raise Exception(f"Failed to upload file: {str(e)}")
