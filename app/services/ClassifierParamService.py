from typing import Optional
from bson import ObjectId

from app.repositories.ClassifierParamRepository import ClassifierParamRepository
from app.models.domain.ClassifierParamModel import ClassifierParamModel
from app.services.GlobalModelInfoService import GlobalModelInfoService
from app.utils.DateTimeUtil import get_current_timestamp
from app.utils.ScenarioContextUtil import build_scenario_filter, get_active_scenario_context

class ClassifierParamService:
    def __init__(self, classifierParamRepository : ClassifierParamRepository):
        self.repository = classifierParamRepository

    async def getAllClassifierParam(
        self,
        scenario_id: Optional[str] = None,
        round_id: Optional[str] = None,
    ) -> list[ClassifierParamModel]:
        query = build_scenario_filter(scenario_id=scenario_id, round_id=round_id)
        allParams = self.repository.getAll(query=query)
        return allParams.to_list()
    
    async def getLatestClassifierParam(self) -> ClassifierParamModel :
        latestClassifierParam = self.repository.getLatest()
        return  ClassifierParamModel(
            weights=latestClassifierParam["weights"],
            bias=latestClassifierParam["bias"]
        ) if latestClassifierParam else None
    
    async def createNewClassifierParam(self, newParam : ClassifierParamModel, globalModelInfoService : GlobalModelInfoService) -> str:
        model_info = await globalModelInfoService.getModelInfo()
        model_version = "-"
        
        if model_info and model_info.get("model_version"):
            model_version = model_info["model_version"]

        scenario_id, round_id, round_number = get_active_scenario_context(
            self.repository.database.database
        )

        newParam = newParam.dict()
        newParam["created_at"] = get_current_timestamp()
        newParam["model_version"] = model_version
        newParam["scenario_id"] = newParam.get("scenario_id") or scenario_id
        newParam["round_id"] = newParam.get("round_id") or round_id
        newParam["round_number"] = (
            newParam.get("round_number")
            if newParam.get("round_number") is not None
            else round_number
        )
        newParam = self.repository.create(newParam=newParam)
        return newParam
    
    async def deleteClassifierParamById(self, id : str):
        if id is not None and not ObjectId.is_valid(id) : return None

        return self.repository.delete_by_id(ObjectId(id))
