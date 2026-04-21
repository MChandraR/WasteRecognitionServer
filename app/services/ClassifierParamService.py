from bson import ObjectId

from app.repositories.ClassifierParamRepository import ClassifierParamRepository
from app.models.domain.ClassifierParamModel import ClassifierParamModel
from app.utils.DataUtil import mongo_to_dict

class ClassifierParamService:
    def __init__(self, classifierParamRepository : ClassifierParamRepository):
        self.repository = classifierParamRepository

    async def getAllClassifierParam(self) -> list[ClassifierParamModel]:
        allParams = self.repository.getAll()
        return allParams.to_list()
    
    async def getLatestClassifierParam(self) -> ClassifierParamModel :
        latestClassifierParam = self.repository.getLatest()
        return  ClassifierParamModel(
            weights=latestClassifierParam["weights"],
            bias=latestClassifierParam["bias"]
        ) if latestClassifierParam else None
    
    async def createNewClassifierParam(self, newParam : ClassifierParamModel) -> str:
        newParam = self.repository.create(newParam=newParam.dict())
        return newParam
    
    async def deleteClassifierParamById(self, id : str):
        if id is not None and not ObjectId.is_valid(id) : return None

        return self.repository.delete_by_id(ObjectId(id))
