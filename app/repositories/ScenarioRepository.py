from bson import ObjectId
from app.services.MongoDBServices import MongoDBService


class ScenarioRepository:
    def __init__(self, mongoDBService: MongoDBService):
        self.container_name = "scenarios"
        self.database = mongoDBService.get_db()[self.container_name]

    def getAll(self):
        return list(self.database.find().sort("created_at", -1))

    def getById(self, scenario_id: str):
        if not ObjectId.is_valid(scenario_id):
            return None
        return self.database.find_one({"_id": ObjectId(scenario_id)})

    def getActive(self):
        return self.database.find_one({"status": "active"}, sort=[("created_at", -1)])

    def create(self, scenario_data: dict):
        return self.database.insert_one(scenario_data)

    def completeActiveScenarios(self, completed_at: int):
        # Mark all previously active scenarios and their active rounds as completed
        self.database.update_many(
            {"status": "active"},
            {
                "$set": {
                    "status": "completed",
                    "completed_at": completed_at,
                    "rounds.$[r].status": "completed",
                    "rounds.$[r].completed_at": completed_at,
                }
            },
            array_filters=[{"r.status": "active"}],
        )

    def completeActiveRounds(self, scenario_id: str, completed_at: int):
        if not ObjectId.is_valid(scenario_id):
            return None
        return self.database.update_one(
            {"_id": ObjectId(scenario_id)},
            {
                "$set": {
                    "rounds.$[r].status": "completed",
                    "rounds.$[r].completed_at": completed_at,
                }
            },
            array_filters=[{"r.status": "active"}],
        )

    def addRound(self, scenario_id: str, round_data: dict):
        if not ObjectId.is_valid(scenario_id):
            return None
        return self.database.update_one(
            {"_id": ObjectId(scenario_id)},
            {"$push": {"rounds": round_data}},
        )

    def updateScenario(self, scenario_id: str, update_fields: dict):
        if not ObjectId.is_valid(scenario_id):
            return None
        return self.database.update_one(
            {"_id": ObjectId(scenario_id)},
            {"$set": update_fields},
        )

    def deleteById(self, scenario_id: str):
        if not ObjectId.is_valid(scenario_id):
            return None
        return self.database.delete_one({"_id": ObjectId(scenario_id)})
