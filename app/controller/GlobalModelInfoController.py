from app.services.GlobalModelInfoService import GlobalModelInfoService

class GlobalModelInfoController:
    @staticmethod
    async def getModelInfo(globalModelInfoService : GlobalModelInfoService):
        return await globalModelInfoService.getModelInfo()