from app.core.container import container

class SessionController:
    def getAllSession():
        return container.sessionService.fetchAllSessions()