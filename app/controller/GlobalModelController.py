import os
from fastapi.responses import FileResponse
import io, base64, torch
from app.models.WeightUpdateModel import WeightUpdateModel
from app.models.api_response.GlobalModelInfoModel import GlobalModelInfoModel
from app.models.api_response.ResponseBody import ResponseBody
from app.services.GlobalModelInfoService import GlobalModelInfoService
from app.services.GlobalModelService import GlobalModelService
from app.core.dependencies import getGlobalModel 
import json
from app.core.auth import verify_jwt_access_token
from fastapi.security import HTTPAuthorizationCredentials
from app.models.GlobalModel import GlobalModel
from app.services.TrainingSessionService import TrainingSessionService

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

    #Fungsi for donwload classifier weights and bias
    @staticmethod
    async def getCurrentWeightForClient(auth : HTTPAuthorizationCredentials = None):
        verify_jwt_access_token(auth)
        with open("model/classifier_params.json", "r") as f:
            data = json.load(f)
        return data
    
    async def get_list_weight(globalModelService :  GlobalModelService):
        return await globalModelService.getAllWeights()

    @staticmethod
    async def update_param(data: WeightUpdateModel, globalModelService : GlobalModelService, trainingSessionService : TrainingSessionService, auth : HTTPAuthorizationCredentials = None):
        userId = verify_jwt_access_token(auth)
        with open("client_weights.json", "w") as f:
            f.write(str(data.json()))

        status, message = await globalModelService.addUpdatedWeightToQueue(userId,  param=data, trainingSessionService=trainingSessionService)

        return ResponseBody[GlobalModelInfoModel](
            status=200,
            message=message,
            data=None
        )
    
    @staticmethod
    async def donwloadGlobalModel(modelType : str = "global", auth : HTTPAuthorizationCredentials = None):
        verify_jwt_access_token(auth)  # Pastikan untuk memverifikasi token sebelum mengizinkan download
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
    async def updateGlobalModel(globalModelService : GlobalModelService, trainingSessionService : TrainingSessionService, globalModel : getGlobalModel):
        updatedEntry = await globalModelService.updateGlobalModel(trainingSessionService,globalModel)
        return updatedEntry

    @staticmethod
    async def evaluateModel(globalModel: GlobalModel, globalModelInfoService : GlobalModelInfoService):
        evaluationResult = globalModel.evaluateModel()
        globalModelnfo = await globalModelInfoService.getModelInfo()
        version = int(globalModelnfo.model_version.split(".")[0]) + 1
        await globalModelInfoService.updateModelInfo(GlobalModelInfoModel(
            model_name="EfficientNetB0",
            model_version=f"{version}.0.0",
            accuracy=evaluationResult["accuracy"],
            last_updated=evaluationResult["timestamp"] 
        ))
        return evaluationResult
