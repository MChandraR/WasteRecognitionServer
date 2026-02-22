from app.services.MongoDBServices import MongoDBService
from datetime import datetime
from app.models.WeightUpdateModel import WeightUpdateModel

class GlobalWeightsRepository:
    def __init__(self, mongoDBService : MongoDBService):
        self.containerName = "global_weights"
        self.database = mongoDBService.get_db()[self.containerName]

    async def fetchAll(self) :
        return self.database.find()
    
    async def createWeightEntry(self, newEntry : WeightUpdateModel ):
        weight_entry = {
            "num_data" : newEntry.num_sample,
            "label_count" : newEntry.label_count,
            "weights": newEntry.weights, # String Base64
            "bias": newEntry.bias,       # String Base64
            "created_at": datetime.utcnow() # Timestamp (PENTING untuk FL)
        }
    
        result =  self.database.insert_one(weight_entry)
  
        weight_entry["id"] = str(result.inserted_id)
        
        return weight_entry
    
    async def fetchLatest(self):
        return self.database.find_one(sort=[('_id', -1)])
    
    async def updateLatest(self, weights: str, bias: str):
        latest_entry = self.fetchLatest()
        if latest_entry:
            latest_entry['weights'] = weights
            latest_entry['bias'] = bias
            await self.database.replace_one({'_id': latest_entry['_id']}, latest_entry)
            return latest_entry
        else:
            return self.createWeightEntry(weights, bias)
        
    async def deleteAll(self):
        return self.database.delete_many({})