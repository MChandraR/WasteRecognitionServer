import os
from fastapi.responses import FileResponse
import io, base64, torch
from app.models.WeightUpdateModel import WeightUpdateModel
from fastapi import Request
from app.services.GlobalModelService import GlobalModelService
from app.core.dependencies import getGlobalModel 
import json

class GlobalModelController:
    async def get_weight(model: getGlobalModel):
        buffer = io.BytesIO()
        torch.save(model.model.state_dict(), buffer)
        buffer.seek(0)

        base64_weights = base64.b64encode(buffer.read()).decode("utf-8")
        return {"weights": base64_weights}
    
    @staticmethod
    async def getLatestWeight(globaModelService : GlobalModelService):
        return  await globaModelService.getLatestWeight()

    @staticmethod
    async def getCurrentWeightForClient():
        with open("model/classifier_params.json", "r") as f:
            data = json.load(f)
        return data
    
    async def get_list_weight(globalModelService :  GlobalModelService):
        return await globalModelService.getAllWeights()

    @staticmethod
    async def update_param(data: WeightUpdateModel, globalModelService : GlobalModelService):
        # buffer = io.BytesIO(base64.b64decode(data.weights))
        # client_state = torch.load(buffer, map_location="cpu")
        with open("client_weights.json", "w") as f:
            f.write(str(data.json()))
        #getGlobalModel().load_state_dict(client_state)
        await globalModelService.addUpdatedWeightToQueue(data)

        print("Received new weights from client!")

        return  {"result": "Weights updated successfully"}
    
    async def getModelInfo(model: getGlobalModel):
        num_params = sum(p.numel() for p in model.model.parameters())
        return {
            "model_name": "EfficientNet-B0",
            "num_parameters": num_params,
            "input_size": (224, 224),
            "num_classes": 6,
            "last_updated": "20 Dec 2025"
        }
    
    @staticmethod
    async def donwloadGlobalModel(modelType : str = "global"):
        file_path = "model/global_model.ptl" if modelType == "global" else "model/backbone.ptl"
    
        if not os.path.exists(file_path):
            return {"error": "File not found"}

        # FileResponse otomatis mengatur Header yang benar
        # media_type="application/octet-stream" memberitahu client ini adalah file biner
        return FileResponse(
            path=file_path, 
            filename="model_terbaru.ptl", 
            media_type="application/octet-stream"
        )
    
    @staticmethod
    async def updateGlobalModel(globalModelService : GlobalModelService, globalModel : getGlobalModel):
        updatedEntry = await globalModelService.updateGlobalModel(globalModel)
        return updatedEntry
    
