from app.services.MongoDBServices import MongoDBService
from app.models.SessionModel import SessionModel

class SessionDataService:
    def __init__(self, mongoDBServices: MongoDBService):
        self.collectionName = "sessions"
        self.database = mongoDBServices

    def fetchAllSessions(self):
        return self.database.get_db()[self.collectionName].find()
    
    def createSession(self, sessionData: SessionModel ):
        self.database.get_db()[self.collectionName].insert_one(sessionData)