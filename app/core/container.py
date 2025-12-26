from app.services.MongoDBServices import MongoDBService
from app.services.UserDataService import UserDataService
from app.models.GlobalModel import GlobalModel

class Container:
    mongo: MongoDBService
    user_data: UserDataService
    global_model: GlobalModel

container = Container()

def init_container():
    container.mongo = MongoDBService()
    container.user_data = UserDataService(container.mongo)
    container.global_model = GlobalModel()
