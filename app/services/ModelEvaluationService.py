from app.repositories.ModelEvaluationRepository import ModelEvaluationRepository
from app.models.domain.ModelEvaluation import ModelEvaluation
from app.utils.ConfusionMatrix import ConfusionMatrix

class ModelEvaluationService:
    def __init__(self, modelEvaluationRepository : ModelEvaluationRepository ):
        self.modelEvaluationRepository = modelEvaluationRepository

    async def createModelEvaluation(self, matrix : list[list[float]]):
        confusion_matrix = ConfusionMatrix(matrix)
        newEvaluation = self.modelEvaluationRepository.create(ModelEvaluation(
            accuracy=confusion_matrix.getAccuracy(),
            error_rate=confusion_matrix.getErrorRate(),
            recall=confusion_matrix.getRecall(),
            precision=confusion_matrix.getPrecision(),
            f1_score=confusion_matrix.getF1Score(),
            confusion_matrix=matrix
        ))
        return newEvaluation
    
    async def getAllModelEvaluationData(self)->list[ModelEvaluation]:
        modelEvaluationData = self.modelEvaluationRepository.get()
        print(modelEvaluationData)

        return modelEvaluationData
