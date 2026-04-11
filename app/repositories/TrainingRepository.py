from app.services.MongoDBServices import MongoDBService
from app.models.domain.TrainingSessionModel import TrainingSessionModel
from app.utils.DataUtil import pydantic_dict
class TrainingRepository:
    def __init__(self, mongoDBService: MongoDBService):
        self.containerName = "training_sessions"
        self.database = mongoDBService.get_db()[self.containerName]
    
    def create(self, sessionData: TrainingSessionModel):
        result = self.database.insert_one(sessionData)
        return result
    
    def agregate(self, query):
        return  self.database.aggregate(query)
    
    def fetchByField(self, field: str, value: str):
        return self.database.find({ field : value})
    
    def fetchByQueryandField(self, query: dict, field: dict):
        return self.database.find(query, field)
    
    def update_many(self, session_id, column_value_dict):
        return self.database.update_many({"_id": {"$in": session_id}}, {"$set": column_value_dict}) 