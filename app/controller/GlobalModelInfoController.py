from app.services.GlobalModelInfoService import GlobalModelInfoService
from app.core.auth import verify_jwt_access_token
from app.models.api_request.ModelInfoRequestModel import ModelInfoRequestModel
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

class GlobalModelInfoController:
    @staticmethod
    async def getModelInfo(auth : HTTPAuthorizationCredentials ,request_data: ModelInfoRequestModel, globalModelInfoService : GlobalModelInfoService):
        verify_jwt_access_token(auth)
        return await globalModelInfoService.getModelInfo()