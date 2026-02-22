from app.models.SessionModel import SessionModel
from app.repositories.SessionRepository import SessionRepository
from app.utils.DateTimeUtil import get_current_timestamp, get_future_timestamp
from app.utils.SessionUtil import generate_session_id

class SessionService:
    def __init__(self, sessionRepository: SessionRepository):
        self.sessionRepository = sessionRepository

    def fetchAllSessions(self):
        return self.sessionRepository.fetchAll()
    
    async def createSession(self, user_id: str):
        newSession = await self.sessionRepository.createSession(
            user_id=user_id,
            token=generate_session_id(),
            created_at=get_current_timestamp(),
            expires_at=get_future_timestamp(hours=6)
        )

        if newSession:
            return newSession
        return None