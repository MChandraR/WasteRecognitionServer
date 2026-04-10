import os
from fastapi.responses import FileResponse, StreamingResponse, RedirectResponse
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
from fastapi.exceptions import HTTPException
from app.models.domain.ClassifierParamModel import ClassifierParamModel
from app.models.GlobalModel import GlobalModel
from app.models.domain.ModelEvaluation import ModelEvaluation
from app.services.TrainingSessionService import TrainingSessionService
from app.services.ModelEvaluationService import ModelEvaluationService
from app.services.ClassifierParamService import ClassifierParamService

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
    async def getCurrentWeightForClient(classifierParamService : ClassifierParamService,  auth : HTTPAuthorizationCredentials = None):
        verify_jwt_access_token(auth)
        classifierParams = await classifierParamService.getLatestClassifierParam()
        return ResponseBody[ClassifierParamModel](
            status=200,
            message="Berhasil",
            data=classifierParams
        )
    
    async def get_list_weight(globalModelService :  GlobalModelService):
        return await globalModelService.getAllWeights()

    @staticmethod
    async def update_param(data: WeightUpdateModel, globalModelService : GlobalModelService, trainingSessionService : TrainingSessionService, auth : HTTPAuthorizationCredentials = None):
        userId = verify_jwt_access_token(auth)
       
        status, message = await globalModelService.addUpdatedWeightToQueue(userId,  param=data, trainingSessionService=trainingSessionService)

        return ResponseBody[GlobalModelInfoModel](
            status=200,
            message=message,
            data=None
        )
    
    @staticmethod
    async def donwloadGlobalModel( globalModel : GlobalModel, modelType : str = "global", auth : HTTPAuthorizationCredentials = None):
        verify_jwt_access_token(auth)  # Pastikan untuk memverifikasi token sebelum mengizinkan download
        
        if globalModel.s3_service :
            buffer = globalModel.getBackboneModdel()
            if buffer :
                s3_object = globalModel.s3_service.s3_client.head_object(
                    Bucket=globalModel.s3_service.bucket_name, 
                    Key="models/backbone.ptl"
                )
                file_size = s3_object['ContentLength']
                return StreamingResponse(
                    buffer, 
                    media_type="application/octet-stream",
                    headers={
                        "Content-Disposition": f"attachment; filename=backbone.ptl",
                        "Content-Length": str(file_size)
                    }
                )
        
        
        file_path = "model/global_model.ptl" if modelType == "global" else "model/backbone.ptl"
        if not os.path.exists(file_path):
            return {"error": "File not found"}

        return FileResponse(
            path=file_path, 
            filename="model_terbaru.ptl", 
            media_type="application/octet-stream"
        )
       
    
    @staticmethod
    async def updateGlobalModel(globalModelService : GlobalModelService, trainingSessionService : TrainingSessionService, globalModelInfoService :GlobalModelInfoService,  globalModel : getGlobalModel):
        updatedEntry = await globalModelService.updateGlobalModel(trainingSessionService,globalModelInfoService, globalModel)
        return updatedEntry

    @staticmethod
    async def evaluateModel(globalModel: GlobalModel, globalModelInfoService : GlobalModelInfoService, modelEvaluationService:ModelEvaluationService):
        evaluationResult = globalModel.evaluateModel()
        globalModelnfo = await globalModelInfoService.getModelInfo()
        await modelEvaluationService.createModelEvaluation(evaluationResult["confusion_matrix"])
        await globalModelInfoService.updateModelInfo(GlobalModelInfoModel(
            id="",
            model_name="EfficientNetB0",
            model_version=str(globalModelnfo["model_version"]),
            accuracy=str(evaluationResult["accuracy"]),
            last_updated=str(evaluationResult["timestamp"] )
        ))
        return evaluationResult
    
    @staticmethod
    async def saveClassifierParamFromGlobalModel(globalModel : GlobalModel, auth : HTTPAuthorizationCredentials):
        verify_jwt_access_token(auth)
        await globalModel.saveClassifierParams()
        return ResponseBody(
            status=200,
            message="Berhasil menyimpan classifier param dari model global !"
        )
    
    @staticmethod
    async def getBackboneModelDownloadURL(globalModel : GlobalModel, modelType : str = "global", auth : HTTPAuthorizationCredentials = None):
        verify_jwt_access_token(auth)  
        
        if globalModel.s3_service:
            try:
                key_name = "models/backbone.ptl" if modelType == "global" else "models/backbone.ptl" # Sesuaikan logic path Anda
                
                # 1. Buat Pre-signed URL (Hanya valid selama 3600 detik / 1 jam)
                presigned_url = globalModel.s3_service.s3_client.generate_presigned_url(
                    ClientMethod='get_object',
                    Params={
                        'Bucket': globalModel.s3_service.bucket_name,
                        'Key': key_name,
                        # Memaksa browser untuk download file dengan nama ini
                        'ResponseContentDisposition': 'attachment; filename=backbone.ptl' 
                    },
                    ExpiresIn=3600
                )
                
                # 2. Redirect klien langsung ke S3
                # Klien (misal: aplikasi mobile) akan otomatis mengikuti redirect ini dan mendownload langsung dari S3
                return RedirectResponse(url=presigned_url)
                
            except Exception as e:
                return {"error": f"Failed to generate download link: {str(e)}"}
        
        # Fallback jika S3 Service tidak ada (misal jalan di local)
        file_path = "model/global_model.ptl" if modelType == "global" else "model/backbone.ptl"
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")

        return FileResponse(
            path=file_path, 
            filename="model_terbaru.ptl", 
            media_type="application/octet-stream"
        )
