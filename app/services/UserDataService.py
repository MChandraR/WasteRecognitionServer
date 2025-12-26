from app.services.MongoDBServices import MongoDBService

class UserDataService():
    def __init__(self, mongoDBServices: MongoDBService):
        super().__init__()
        self.collectionName = "users"
        self.database = mongoDBServices

    def fetchAllUsers(self):
        return self.database.get_db()[self.collectionName].find()
    
    def fetchUserByUsername(self, username: str):
        return self.database.get_db()[self.collectionName].find_one({"username": username})
    
    def createUser(self, username: str, password: str):
        user = {
            "username": username,
            "password": password
        }
        self.database.get_db()[self.collectionName].insert_one(user)