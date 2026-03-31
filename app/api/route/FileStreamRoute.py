from fastapi import Request
from fastapi.routing import APIRouter
from app.controller.FileStreamController import FileStreamController
from app.services.GoogleCloudService import GoogleCloudService

def FileStreamRoute(router: APIRouter):
    @router.get("/upload_test")
    async def upload_test(request:Request):
        return await FileStreamController.upload_file(request)