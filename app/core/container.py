from app.services.MongoDBServices import MongoDBService
from app.services.UserDataService import UserDataService

class Container:
    mongo: MongoDBService
    user_data: UserDataService

container = Container()

def init_container():
    container.mongo = MongoDBService()
    container.user_data = UserDataService(container.mongo)
