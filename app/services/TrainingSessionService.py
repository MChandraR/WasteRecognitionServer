from typing import List

from bson import ObjectId

from app.repositories.TrainingRepository import TrainingRepository
from app.models.domain.TrainingSessionModel import TrainingSessionModel
from app.utils.DataUtil import mongo_to_dict

class TrainingSessionService:
    def __init__(self, training_repository: TrainingRepository):
        self.training_repository = training_repository

    async def createTrainingSession(self, sessionData: TrainingSessionModel):
        return  self.training_repository.create(sessionData)
    
    async def fetchIdOfPendingSession(self) -> TrainingSessionModel:
        # Hanya ambil field weight_id supaya bisa mencocokkan global_weights._id
        cursor = self.training_repository.fetchByQueryandField({"status": "pending"}, {"weight_id": 1})
        pending_sessions = list(cursor)
        return mongo_to_dict(pending_sessions)
    
    async def updateSessionStatus(self, session_id : List[ObjectId], new_status: str):
        self.training_repository.update_many(session_id, {"status": new_status})