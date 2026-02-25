from app.services.GlobalModelInfoService import GlobalModelInfoService
from app.core.auth import verify_jwt_access_token
from app.models.api_request.ModelInfoRequestModel import ModelInfoRequestModel

class GlobalModelInfoController:
    @staticmethod
    async def getModelInfo(request_data: ModelInfoRequestModel, globalModelInfoService : GlobalModelInfoService):
        verify_jwt_access_token(request_data.authToken)
        return await globalModelInfoService.getModelInfo()