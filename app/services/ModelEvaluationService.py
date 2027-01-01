from typing import Optional
from app.repositories.ModelEvaluationRepository import ModelEvaluationRepository
from app.models.domain.ModelEvaluation import ModelEvaluation
from app.services.GlobalModelInfoService import GlobalModelInfoService
from app.utils.ConfusionMatrix import ConfusionMatrix
from app.utils.DateTimeUtil import get_current_timestamp
from app.utils.ScenarioContextUtil import build_scenario_filter, get_active_scenario_context

class ModelEvaluationService:
    def __init__(self, modelEvaluationRepository : ModelEvaluationRepository ):
        self.modelEvaluationRepository = modelEvaluationRepository

    async def createModelEvaluation(
        self,
        loss: float,
        matrix: list[list[float]],
        globalModelInfoService: GlobalModelInfoService,
        scenario_id: Optional[str] = None,
        round_id: Optional[str] = None,
        round_number: Optional[int] = None,
    ):
        confusion_matrix = ConfusionMatrix(matrix)
        modelInfo = await globalModelInfoService.getModelInfo()
        model_version = modelInfo["model_version"] if modelInfo and modelInfo.get("model_version") else "-"
        if scenario_id is None or round_id is None:
            active_sid, active_rid, active_rnum = get_active_scenario_context(
                self.modelEvaluationRepository.database.database
            )
            scenario_id = scenario_id or active_sid
            round_id = round_id or active_rid
            round_number = round_number if round_number is not None else active_rnum

        newEvaluation = self.modelEvaluationRepository.create(ModelEvaluation(
            accuracy=confusion_matrix.getAccuracy(),
            error_rate=confusion_matrix.getErrorRate(),
            recall=confusion_matrix.getRecall(),
            precision=confusion_matrix.getPrecision(),
            f1_score=confusion_matrix.getF1Score(),
            loss=loss,
            confusion_matrix=matrix,
            model_version=model_version,
            created_at=get_current_timestamp(),
            scenario_id=scenario_id,
            round_id=round_id,
            round_number=round_number,
        ))
        return newEvaluation
    
    async def getAllModelEvaluationData(
        self,
        scenario_id: Optional[str] = None,
        round_id: Optional[str] = None,
    ) -> list[ModelEvaluation]:
        query = build_scenario_filter(scenario_id=scenario_id, round_id=round_id)
        modelEvaluationData = self.modelEvaluationRepository.get(query=query)

        return modelEvaluationData
