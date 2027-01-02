from fastapi import Depends, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.controller.ScenarioController import ScenarioController
from app.core.dependencies import (
    getGlobalModelInfoService,
    getModelEvaluationService,
    getScenarioService,
)
from app.models.api_request.ScenarioRequest import (
    CreateRoundRequest,
    CreateScenarioRequest,
    RenameScenarioRequest,
)
from app.services.GlobalModelInfoService import GlobalModelInfoService
from app.services.ModelEvaluationService import ModelEvaluationService
from app.services.ScenarioService import ScenarioService

auth = HTTPBearer(auto_error=False)


def ScenarioRoute(router):
    @router.get("/api/scenarios")
    async def get_all_scenarios(
        response: Response,
        auth: HTTPAuthorizationCredentials = Depends(auth),
        scenarioService: ScenarioService = Depends(getScenarioService),
    ):
        return await ScenarioController.getAllScenarios(
            response=response,
            scenarioService=scenarioService,
            auth=auth,
        )

    @router.get("/api/scenarios/active")
    async def get_active_scenario(
        response: Response,
        auth: HTTPAuthorizationCredentials = Depends(auth),
        scenarioService: ScenarioService = Depends(getScenarioService),
    ):
        return await ScenarioController.getActiveScenario(
            response=response,
            scenarioService=scenarioService,
            auth=auth,
        )

    @router.get("/api/scenarios/{scenario_id}")
    async def get_scenario_by_id(
        scenario_id: str,
        response: Response,
        auth: HTTPAuthorizationCredentials = Depends(auth),
        scenarioService: ScenarioService = Depends(getScenarioService),
    ):
        return await ScenarioController.getScenarioById(
            scenario_id=scenario_id,
            response=response,
            scenarioService=scenarioService,
            auth=auth,
        )

    @router.post("/api/scenarios")
    async def create_scenario(
        request: Request,
        body: CreateScenarioRequest,
        response: Response,
        auth: HTTPAuthorizationCredentials = Depends(auth),
        scenarioService: ScenarioService = Depends(getScenarioService),
        globalModelInfoService: GlobalModelInfoService = Depends(getGlobalModelInfoService),
        modelEvaluationService: ModelEvaluationService = Depends(getModelEvaluationService),
    ):
        return await ScenarioController.createScenario(
            request=request,
            body=body,
            response=response,
            scenarioService=scenarioService,
            globalModelInfoService=globalModelInfoService,
            modelEvaluationService=modelEvaluationService,
            auth=auth,
        )

    @router.post("/api/scenarios/{scenario_id}/rounds")
    async def create_round(
        scenario_id: str,
        body: CreateRoundRequest,
        response: Response,
        auth: HTTPAuthorizationCredentials = Depends(auth),
        scenarioService: ScenarioService = Depends(getScenarioService),
    ):
        return await ScenarioController.createRound(
            scenario_id=scenario_id,
            body=body,
            response=response,
            scenarioService=scenarioService,
            auth=auth,
        )

    @router.patch("/api/scenarios/{scenario_id}")
    async def rename_scenario(
        scenario_id: str,
        body: RenameScenarioRequest,
        response: Response,
        auth: HTTPAuthorizationCredentials = Depends(auth),
        scenarioService: ScenarioService = Depends(getScenarioService),
    ):
        return await ScenarioController.renameScenario(
            scenario_id=scenario_id,
            body=body,
            response=response,
            scenarioService=scenarioService,
            auth=auth,
        )
