from typing import List

from bson import ObjectId
import datetime
from app.repositories.TrainingRepository import TrainingRepository
from app.models.domain.TrainingSessionModel import TrainingSessionModel
from app.models.domain.TrainingLabelCount import TrainingLabelCount
from app.models.domain.TotalTrainingCountModel import TotalTrainingCountModel
from app.utils.DataUtil import mongo_to_dict

class TrainingSessionService:
    def __init__(self, training_repository: TrainingRepository):
        self.training_repository = training_repository
        

    async def createTrainingSession(self, sessionData: TrainingSessionModel):
        return  self.training_repository.create(sessionData)
    
    async def getTotalCountOfTrainingSessionBasedOnStatus(self) -> TotalTrainingCountModel:
        totalTrainingCount = self.training_repository.agregate([
            {
                "$group": {
                    "_id": None,
                    "total_pending": {
                        "$sum": {"$cond": [{"$eq": ["$status", "pending"]}, 1, 0]}
                    },
                    "total_trained": {
                        "$sum": {"$cond": [{"$eq": ["$status", "trained"]}, 1, 0]}
                    }
                }
            }
        ]).to_list()

        return TotalTrainingCountModel(
            total_pending=totalTrainingCount[0]["total_pending"],
            total_trained=totalTrainingCount[0]["total_trained"]
        )
    
    async def fetchIdOfPendingSession(self) -> TrainingSessionModel:
        # Hanya ambil field weight_id supaya bisa mencocokkan global_weights._id
        cursor = self.training_repository.fetchByQueryandField({"status": "pending"}, {"weight_id": 1})
        pending_sessions = list(cursor)
        return mongo_to_dict(pending_sessions)

    async def fetchIdandLabelCountOfPendingSession(self) :
        # Hanya ambil field weight_id supaya bisa mencocokkan global_weights._id
        cursor = self.training_repository.fetchByQueryandField({"status": "pending"}, {"weight_id": 1, "num_data" : 1})
        pending_sessions =list(cursor)
        return mongo_to_dict(pending_sessions)
    
    async def updateSessionStatus(self, session_id : List[ObjectId], new_status: str):
        self.training_repository.update_many(session_id, {"status": new_status})
    
    async def checkIfSessionPendingForUser(self, user_id: str) -> bool:
        print("Checking pending session for user_id:", user_id)
        trainingSessionCursor = self.training_repository.fetchByQueryandField({"status": "pending", "user_id": user_id}, {"weight_id": 1})
        trainingSessionList = trainingSessionCursor.to_list(length=None)
        has_pending = len(trainingSessionList) > 0
        return has_pending
    
    async def getTrainingSessionForUser(self, user_id: str, user_role : str, status : str) -> List[TrainingSessionModel]:
        query = {}
        if status and status != "" : query["status"] = status
        if user_id and user_id != "" and  user_role != "admin" : query["user_id"] = user_id
        trainingSessionCursor = self.training_repository.fetchByQuery(query=query)
        trainingSessionList = trainingSessionCursor.to_list() if trainingSessionCursor is not None  else [] 
        return [ 
            TrainingSessionModel(
                user_id=session["user_id"],
                session_id=str(session["_id"]),
                num_data = session["num_data"],
                label_count = session["label_count"],
                weight_id=str(session["weight_id"]),
                status=session["status"],
                average_loss=session["average_loss"],
                loss=session["loss"],
                created_at=str(session["created_at"])
            ) for session in
            mongo_to_dict(trainingSessionList) ]
    
    async def getTrainingProgress(self):
        pipeline = [
             {
                "$match" : {
                    "status" : "pending"
                }
            },
            {
                "$addFields": {
                    "user_id_obj": { "$toObjectId": "$user_id" }
                }
            },
            {
                "$lookup" : {
                    "from" : "users",
                    "localField" : "user_id_obj",
                    "foreignField" : "_id",
                    "as" : "user_info"
                }
            },
            {
                "$unwind" : {
                    "path" : "$user_info",
                    "preserveNullAndEmptyArrays" : True,
                }
            },
            {
                "$match" : {
                    "user_info.is_assigned" : True
                }
            },
            {
                "$project" : {
                    "_id" : 1,
                    "weight_id" : 1,
                    "num_data" : 1,
                    "label_count" : 1,
                    "average_loss" : 1,
                    "loss" : 1,
                    "status" : 1,
                    "user_id" : 1,
                    "session_id" : 1,
                    "created_at" : 1
                },
            },
            
            
        ]
        trainingProgress = self.training_repository.agregate(pipeline).to_list()
        trainingProgress = [
            {   
                **data,
                "session_id" : str(data["_id"]),
                "_id" : "",
                "created_at" : data["created_at"].strftime("%d-%m-%Y %H:%M:%S")
            }
            for data in trainingProgress
        ]
        return trainingProgress
    
    async def getDistributedLabelFromTraining(self) -> TrainingLabelCount:
        distributedLabelCount = self.training_repository.fetchByQueryandField( { "status" : "trained"}, { "label_count" : 1}).to_list()
        matrix = [ data["label_count"] for data in distributedLabelCount]

        distributedLabel = [sum(labelList) for labelList in zip(*matrix)]
        print(distributedLabel)

        return TrainingLabelCount(
            label_count=distributedLabel
        )