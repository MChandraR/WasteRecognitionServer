import asyncio
import re
import uuid
from typing import Optional

from app.models.GlobalModel import GlobalModel
from app.models.api_response.GlobalModelInfoModel import GlobalModelInfoModel
from app.models.domain.ScenarioModel import RoundModel, ScenarioModel
from app.repositories.ScenarioRepository import ScenarioRepository
from app.services.GlobalModelInfoService import GlobalModelInfoService
from app.services.ModelEvaluationService import ModelEvaluationService
from app.utils.DateTimeUtil import get_current_timestamp


def _sanitize_s3_folder_name(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "_", name.strip()).strip("_")
    return cleaned or "unnamed"


def _serialize_scenario(doc: Optional[dict]) -> Optional[dict]:
    if not doc:
        return None
    serialized = dict(doc)
    serialized["id"] = str(serialized.pop("_id"))
    return serialized


class ScenarioService:
    def __init__(self, scenario_repository: ScenarioRepository):
        self.repository = scenario_repository

    async def getAllScenarios(self) -> list[dict]:
        return [_serialize_scenario(doc) for doc in self.repository.getAll()]

    async def getActiveScenario(self) -> Optional[dict]:
        return _serialize_scenario(self.repository.getActive())

    async def getScenarioById(self, scenario_id: str) -> Optional[dict]:
        return _serialize_scenario(self.repository.getById(scenario_id))

    async def getActiveContext(self) -> tuple[Optional[str], Optional[str], Optional[int]]:
        """Return (scenario_id, round_id, round_number) for the active scenario/round."""
        active = self.repository.getActive()
        if not active:
            return None, None, None
        scenario_id = str(active["_id"])
        active_round = next(
            (r for r in reversed(active.get("rounds", [])) if r.get("status") == "active"),
            None,
        )
        if not active_round and active.get("rounds"):
            active_round = active["rounds"][-1]
        if not active_round:
            return scenario_id, None, None
        return scenario_id, active_round.get("round_id"), active_round.get("round_number")

    async def createScenario(
        self,
        name: str,
        description: str,
        app_state,
        globalModelInfoService: GlobalModelInfoService,
        modelEvaluationService: ModelEvaluationService,
    ) -> dict:
        now = get_current_timestamp()
        prev_active = self.repository.getActive()
        archive_folder = _sanitize_s3_folder_name(prev_active["name"]) if prev_active else "legacy"

        # 1. Tandai skenario & ronde aktif sebelumnya sebagai completed (data tidak dihapus)
        self.repository.completeActiveScenarios(now)

        # 2. Pindahkan isi models/ dan datasets/ ke archived/{nama_skenario}/ lalu reset models/ dari default/
        s3_service = app_state.s3_service
        await asyncio.to_thread(s3_service.move_directory, "models/", f"archived/{archive_folder}/models/")
        await asyncio.to_thread(s3_service.move_directory, "datasets/", f"archived/{archive_folder}/datasets/")
        reset_ok = await asyncio.to_thread(s3_service.reset_models_from_default)
        if not reset_ok:
            raise RuntimeError("Gagal menyalin file model dari folder default/ di S3.")

        # 3. Simpan skenario baru beserta ronde awal (ronde 1)
        initial_round = RoundModel(
            round_id=str(uuid.uuid4()),
            round_number=1,
            status="active",
            created_at=now,
        )
        new_scenario = ScenarioModel(
            name=name,
            description=description or "",
            status="active",
            created_at=now,
            rounds=[initial_round],
        )
        insert_res = self.repository.create(new_scenario.model_dump())
        scenario_id = str(insert_res.inserted_id)

        # 4. Reset info model global ke versi awal sebelum evaluasi fresh model
        await globalModelInfoService.updateModelInfo(
            GlobalModelInfoModel(
                id="",
                model_name="EfficientNetB0",
                model_version="1.0.0",
                accuracy="-",
                f1_score="-",
                error_rate="-",
                last_updated=str(now),
            )
        )

        # 5. Muat ulang GlobalModel di app.state dari S3 (fresh model)
        fresh_model = await asyncio.to_thread(
            GlobalModel,
            app_state.classifier_param_service,
            globalModelInfoService,
            s3_service,
        )
        app_state.global_model = fresh_model

        # 6. Trigger evaluasi otomatis pada model fresh untuk mengisi global_model_info & evaluasi ronde 1
        evaluation_result = await asyncio.to_thread(fresh_model.evaluateModel)
        if evaluation_result:
            await modelEvaluationService.createModelEvaluation(
                evaluation_result["loss"],
                evaluation_result["confusion_matrix"],
                globalModelInfoService=globalModelInfoService,
                scenario_id=scenario_id,
                round_id=initial_round.round_id,
                round_number=initial_round.round_number,
            )
            await globalModelInfoService.updateModelInfo(
                GlobalModelInfoModel(
                    id="",
                    model_name="EfficientNetB0",
                    model_version="1.0.0",
                    accuracy=str(evaluation_result["accuracy"]),
                    f1_score=str(evaluation_result.get("f1_score", "-")),
                    error_rate=str(evaluation_result.get("error_rate", "-")),
                    last_updated=str(evaluation_result["timestamp"]),
                )
            )

        created = await self.getScenarioById(scenario_id)
        return created

    async def createRound(self, scenario_id: str, round_number: Optional[int] = None) -> Optional[dict]:
        scenario = self.repository.getById(scenario_id)
        if not scenario:
            return None

        now = get_current_timestamp()
        self.repository.completeActiveRounds(scenario_id, now)

        existing_rounds = scenario.get("rounds", [])
        next_number = round_number if round_number is not None else (
            max((r.get("round_number", 0) for r in existing_rounds), default=0) + 1
        )

        new_round = RoundModel(
            round_id=str(uuid.uuid4()),
            round_number=next_number,
            status="active",
            created_at=now,
        )
        self.repository.addRound(scenario_id, new_round.model_dump())
        return await self.getScenarioById(scenario_id)

    async def renameScenario(
        self,
        scenario_id: str,
        name: str,
        description: Optional[str] = None,
    ) -> Optional[dict]:
        scenario = self.repository.getById(scenario_id)
        if not scenario:
            return None

        cleaned_name = name.strip()
        if not cleaned_name:
            raise ValueError("Nama skenario tidak boleh kosong.")

        update_fields = {"name": cleaned_name}
        if description is not None:
            update_fields["description"] = description.strip()

        self.repository.updateScenario(scenario_id, update_fields)
        return await self.getScenarioById(scenario_id)
