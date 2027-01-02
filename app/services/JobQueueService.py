import asyncio
import time
import uuid
from typing import Awaitable, Callable, Optional


class JobQueueService:
    """
    Singleton in-memory job manager untuk memastikan proses berat
    ('averaging' dan 'evaluation') tidak berjalan bersamaan dan tidak
    dapat di-trigger ulang selama proses sebelumnya masih 'running'.
    """

    def __init__(self):
        self._lock = asyncio.Lock()
        self._state: dict = {
            "job_id": None,
            "job_type": None,
            "status": "idle",  # idle | running | completed | failed
            "progress": 0,
            "message": "Tidak ada proses yang berjalan.",
            "started_at": None,
            "finished_at": None,
            "error": None,
        }
        self._task: Optional[asyncio.Task] = None

    def get_status(self) -> dict:
        return dict(self._state)

    def update_progress(self, progress: int, message: str):
        self._state["progress"] = max(0, min(100, int(progress)))
        self._state["message"] = message

    async def start_job(
        self,
        job_type: str,
        initial_message: str,
        coro_factory: Callable[[Callable[[int, str], None]], Awaitable[None]],
    ) -> tuple[bool, dict]:
        async with self._lock:
            if self._state["status"] == "running":
                return False, dict(self._state)

            job_id = str(uuid.uuid4())
            self._state = {
                "job_id": job_id,
                "job_type": job_type,
                "status": "running",
                "progress": 5,
                "message": initial_message,
                "started_at": int(time.time()),
                "finished_at": None,
                "error": None,
            }

            async def _runner():
                try:
                    await coro_factory(self.update_progress)
                    self._state["status"] = "completed"
                    self._state["progress"] = 100
                    if not self._state["message"] or self._state["progress"] < 100:
                        self._state["message"] = f"Proses {job_type} selesai."
                    self._state["finished_at"] = int(time.time())
                except Exception as exc:
                    self._state["status"] = "failed"
                    self._state["error"] = str(exc)
                    self._state["message"] = f"Proses {job_type} gagal: {exc}"
                    self._state["finished_at"] = int(time.time())

            self._task = asyncio.create_task(_runner())
            return True, dict(self._state)
