from fastapi import HTTPException, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials

from app.core.auth import verify_jwt_access_token
from app.models.api_request.ScenarioRequest import (
    CreateRoundRequest,
    CreateScenarioRequest,
    RenameScenarioRequest,
)
from app.models.api_response.ResponseBody import ResponseBody
from app.services.GlobalModelInfoService import GlobalModelInfoService
from app.services.ModelEvaluationService import ModelEvaluationService
from app.services.ScenarioService import ScenarioService


class ScenarioController:
    @staticmethod
    async def getAllScenarios(
        response: Response,
        scenarioService: ScenarioService,
        auth: HTTPAuthorizationCredentials,
    ):
        verify_jwt_access_token(auth, adminonly=True)
        scenarios = await scenarioService.getAllScenarios()
        response.status_code = status.HTTP_200_OK
        return ResponseBody(
            status=200,
            message="Berhasil mengambil daftar skenario.",
            data=scenarios,
        )

    @staticmethod
    async def getActiveScenario(
        response: Response,
        scenarioService: ScenarioService,
        auth: HTTPAuthorizationCredentials,
    ):
        verify_jwt_access_token(auth, adminonly=False)
        active = await scenarioService.getActiveScenario()
        response.status_code = status.HTTP_200_OK
        return ResponseBody(
            status=200,
            message="Berhasil mengambil skenario aktif.",
            data=active,
        )

    @staticmethod
    async def getScenarioById(
        scenario_id: str,
        response: Response,
        scenarioService: ScenarioService,
        auth: HTTPAuthorizationCredentials,
    ):
        verify_jwt_access_token(auth, adminonly=True)
        scenario = await scenarioService.getScenarioById(scenario_id)
        if not scenario:
            raise HTTPException(status_code=404, detail="Skenario tidak ditemukan.")
        response.status_code = status.HTTP_200_OK
        return ResponseBody(
            status=200,
            message="Berhasil mengambil detail skenario.",
            data=scenario,
        )

    @staticmethod
    async def createScenario(
        request: Request,
        body: CreateScenarioRequest,
        response: Response,
        scenarioService: ScenarioService,
        globalModelInfoService: GlobalModelInfoService,
        modelEvaluationService: ModelEvaluationService,
        auth: HTTPAuthorizationCredentials,
    ):
        verify_jwt_access_token(auth, adminonly=True)
        created = await scenarioService.createScenario(
            name=body.name,
            description=body.description or "",
            app_state=request.app.state,
            globalModelInfoService=globalModelInfoService,
            modelEvaluationService=modelEvaluationService,
        )
        response.status_code = status.HTTP_201_CREATED
        return ResponseBody(
            status=201,
            message="Berhasil membuat skenario baru, mereset model dari default, dan menjalankan evaluasi awal.",
            data=created,
        )

    @staticmethod
    async def createRound(
        scenario_id: str,
        body: CreateRoundRequest,
        response: Response,
        scenarioService: ScenarioService,
        auth: HTTPAuthorizationCredentials,
    ):
        verify_jwt_access_token(auth, adminonly=True)
        updated = await scenarioService.createRound(
            scenario_id=scenario_id,
            round_number=body.round_number,
        )
        if not updated:
            raise HTTPException(status_code=404, detail="Skenario tidak ditemukan.")
        response.status_code = status.HTTP_201_CREATED
        return ResponseBody(
            status=201,
            message="Berhasil membuat ronde baru.",
            data=updated,
        )

    @staticmethod
    async def renameScenario(
        scenario_id: str,
        body: RenameScenarioRequest,
        response: Response,
        scenarioService: ScenarioService,
        auth: HTTPAuthorizationCredentials,
    ):
        verify_jwt_access_token(auth, adminonly=True)
        try:
            updated = await scenarioService.renameScenario(
                scenario_id=scenario_id,
                name=body.name,
                description=body.description,
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        if not updated:
            raise HTTPException(status_code=404, detail="Skenario tidak ditemukan.")
        response.status_code = status.HTTP_200_OK
        return ResponseBody(
            status=200,
            message="Berhasil mengubah nama skenario.",
            data=updated,
        )
