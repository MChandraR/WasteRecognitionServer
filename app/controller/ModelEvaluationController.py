from typing import Optional
from fastapi import Response, status
from fastapi.security import HTTPAuthorizationCredentials
from app.services.ModelEvaluationService import ModelEvaluationService
from app.models.api_response.ResponseBody import ResponseBody
from app.models.api_response.ModelEvaluationDataResponse import ModelEvaluationDataResponse

class ModelEvaluationController:
    @staticmethod
    async def getModelEvaluationData(
        response : Response,
        auth : HTTPAuthorizationCredentials,
        modelEvaluatoinService : ModelEvaluationService,
        scenario_id : Optional[str] = None,
        round_id : Optional[str] = None,
    ):
        modelEvaluationData = await modelEvaluatoinService.getAllModelEvaluationData(
            scenario_id=scenario_id,
            round_id=round_id,
        )
        response.status_code = status.HTTP_200_OK if modelEvaluationData is not None else status.HTTP_500_INTERNAL_SERVER_ERROR
        return ResponseBody[list[ModelEvaluationDataResponse]](
            status=response.status_code,
            message="Berhasil mengambil data evaluasi model" if modelEvaluationData is not None else "Gagal mengambil data evaluasi model!",
            data=modelEvaluationData
        )