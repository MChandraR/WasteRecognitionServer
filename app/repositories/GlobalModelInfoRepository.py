from app.services.MongoDBServices import MongoDBService

class GlobalModelInfoRepository:
    def __init__(self, mongoDBService : MongoDBService):
        self.containerName = "global_model_info"
        self.database = mongoDBService.get_db()[self.containerName]

    def get_global_model_info(self):
        # Implement the logic to retrieve global model information from the database
        # This is a placeholder implementation and should be replaced with actual database queries
        return {
            "model_name": "Example Model",
            "version": "1.0",
            "description": "This is an example global model information."
        }