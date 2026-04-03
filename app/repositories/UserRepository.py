from app.services.MongoDBServices import MongoDBService

class UserRepository:
    def __init__(self, mongoDBService : MongoDBService):
        self.collectionName = "users"
        self.database = mongoDBService.get_db()[self.collectionName]

    def fetchAll(self):
        return self.database.find()

    def countUsers(self):
        return self.database.count_documents({})
    
    def fetchByField(self, field: str, value: str):
        return self.database.find_one({ field : value})
        
    def createUser(self, username: str, password: str):
        user = {
            "username": username,
            "password": password
        }
        self.database.insert_one(user)