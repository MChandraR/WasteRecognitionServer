from app.services.GlobalModelInfoService import GlobalModelInfoService
from app.core.auth import verify_jwt_access_token
from app.models.api_request.ModelInfoRequestModel import ModelInfoRequestModel
from app.models.api_response.GlobalModelInfoModel import GlobalModelInfoModel
from app.models.api_response.ResponseBody import ResponseBody
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.utils.DataUtil import pydantic_dict

class GlobalModelInfoController:
    @staticmethod
    async def getModelInfo(auth : HTTPAuthorizationCredentials ,globalModelInfoService : GlobalModelInfoService) -> ResponseBody[GlobalModelInfoModel]:
        verify_jwt_access_token(auth)
        modelInfo = await globalModelInfoService.getModelInfo()
        return ResponseBody[GlobalModelInfoModel](
            status=200,
            message="Successfully retrieved model info",
            data=modelInfo
        )