from app.services.MongoDBServices import MongoDBService
from app.models.domain.TrainingSessionModel import TrainingSessionModel
from utils.DataUtil import pydantic_dict
class TrainingRepository:
    def __init__(self, mongoDBService: MongoDBService):
        self.containerName = "training_sessions"
        self.database = mongoDBService.get_db()[self.containerName]
    
    def create(self, sessionData: TrainingSessionModel):
        result = self.database.insert_one(sessionData)
        return pydantic_dict(result)
    
    def fetchByField(self, field: str, value: str):
        return self.database.find_one({ field : value})