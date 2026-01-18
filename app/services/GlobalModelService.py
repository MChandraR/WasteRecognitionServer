from app.repositories.GlobalWeightsRepository import GlobalWeightsRepository
from app.helper.GlobalModelError import InvalidGlobalModelParamError
from app.models.RawWeightModel import RawWeightModel
from app.models.GlobalModel import GlobalModel
from app.utils.DataUtil import base64decode,decode_bias, decode_weights_2d
from app.utils.TensorUtil import convertWeightsToTensor

class GlobalModelService:
    def __init__(self, globalWeightRepository: GlobalWeightsRepository):
        self.globalWeightRepository = globalWeightRepository

    async def addUpdatedWeightToQueue(self, param):
        try:
            await self.globalWeightRepository.createWeightEntry(param)
        except Exception as e:
            raise InvalidGlobalModelParamError 
        
    async def getAllWeights(self) -> RawWeightModel:
        weightDataList = await self.globalWeightRepository.fetchAll()

        mapped_result = [
            {
                "id": str(item["_id"]), # Sertakan ID agar bisa dilacak
                "weights": decode_weights_2d(item["weights"], 6, 1280),
                "bias": decode_bias(item["bias"]),
                "created_at": item.get("created_at") # Opsional: sertakan waktu
            }
            for item in weightDataList # <-- Loop di sini
        ]
        
        return mapped_result
    
    async def getLatestWeight(self) -> RawWeightModel:
        data = await self.globalWeightRepository.fetchLatest()
        mapped = {
                "weights":data["weights"],
                "bias":data["bias"],
            }
        return mapped
    
    async def updateGlobalModel(self, globalModel : GlobalModel):
        weightList = await self.globalWeightRepository.fetchAll()
        if not weightList:
            raise InvalidGlobalModelParamError("No weight data available to update the global model.")
        
        mapped_weightList = [
            {
                "weights": decode_weights_2d(item["weights"], 6, 1280),
                "bias": decode_bias(item["bias"]),
                "num_data": item["num_data"]
            }
            for item in weightList
        ]

        client_state_dict_list = convertWeightsToTensor(mapped_weightList)
        new_global_state_dict = globalModel.FederatedAveraging(client_state_dict_list)
        await self.globalWeightRepository.deleteAll()

        return {
            "result": "Global model updated successfully" if new_global_state_dict else "Failed to update global model"
        }
        