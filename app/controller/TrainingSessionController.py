from typing import List

from fastapi.params import Depends
from fastapi.security import HTTPAuthorizationCredentials
from app.core import auth
from app.models.api_response.TrainingStatusResponseModel import TrainingStatusResponseModel
from app.models.api_response.ResponseBody import ResponseBody
from app.models.domain.TrainingSessionModel import TrainingSessionModel
from app.services.TrainingSessionService import TrainingSessionService
from app.core.auth import decode_jwt_access_token

class TrainingSessionController:
    @staticmethod
    async def index(trainingService: TrainingSessionService, auth: HTTPAuthorizationCredentials = Depends(auth)) -> ResponseBody[TrainingSessionModel]:
        user_id = decode_jwt_access_token(auth.credentials)
        trainingSessionData = await trainingService.getTrainingSessionForUser(user_id)
        return ResponseBody[List[TrainingSessionModel]](
            status=200,
            message="Successfully retrieved training session data",
            data=trainingSessionData
        )

    @staticmethod
    async def isTrainingSessionOpen(trainingService: TrainingSessionService , query: str = None, auth: HTTPAuthorizationCredentials = Depends(auth) ) -> ResponseBody[TrainingStatusResponseModel]:
        user_id = decode_jwt_access_token(auth.credentials)
        isTrainingOpenforClient = await trainingService.checkIfSessionPendingForUser(user_id)
        return ResponseBody[TrainingStatusResponseModel](
            status=200,
            message="Successfully retrieved training session status",
            data=TrainingStatusResponseModel(isopen=not isTrainingOpenforClient)
        )