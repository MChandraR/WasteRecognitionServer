from app.repositories.GlobalModelInfoRepository import GlobalModelInfoRepository
from app.models.GlobalModelInfo import GlobalModelInfo

class GlobalModelInfoService:
    def __init__(self, globalModelInfoRepository: GlobalModelInfoRepository):
        self.globalModelInfoRepository = globalModelInfoRepository
        global_model_info = globalModelInfoRepository.get_global_model_info()
        if global_model_info == None or global_model_info == {}:
            global_model_info : GlobalModelInfo = GlobalModelInfo(
                model_name="EfficientNet-B0",
                model_version="1.0.0",
                last_updated="-"
            )
            globalModelInfoRepository.create_global_model_info(global_model_info)

    
    async def getModelInfo(self) -> GlobalModelInfo :
        return self.globalModelInfoRepository.get_global_model_info()