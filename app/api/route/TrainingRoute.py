from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends
from app.controller.TrainingSessionController import TrainingSessionController
from app.services import TrainingSessionService
from app.core.dependencies import getTrainingSessionService

auth = HTTPBearer(auto_error=False)

def TrainingRoute(router):
    @router.get("/api/training")
    async def index(trainingService: TrainingSessionService = Depends(getTrainingSessionService), auth: HTTPAuthorizationCredentials = Depends(auth)):
        return await TrainingSessionController.index(trainingService=trainingService, auth=auth)

    @router.get("/api/training/status")
    async def isTrainingSessionOpen(query: str = None, auth: HTTPAuthorizationCredentials = Depends(auth), trainingService :TrainingSessionService= Depends(getTrainingSessionService)):
        return await TrainingSessionController.isTrainingSessionOpen(trainingService=trainingService, query=query, auth=auth)