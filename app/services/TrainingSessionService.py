from app.repositories.TrainingRepository import TrainingRepository
from app.models.domain.TrainingSessionModel import TrainingSessionModel

class TrainingSessionService:
    def __init__(self, training_repository: TrainingRepository):
        self.training_repository = training_repository

    async def createTrainingSession(self, sessionData: TrainingSessionModel):
        return await self.training_repository.create(sessionData)
    
    async def fetchPendingSession(self):
        return await self.training_repository.fetchByField("status", "pending")