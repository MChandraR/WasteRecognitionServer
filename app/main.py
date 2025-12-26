from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from app.api.router import router
from app.core.container import init_container
import io, base64, torch

from GlobalModel import GlobalModel


app = FastAPI(title="Federated Learning Server")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

global_model = GlobalModel()



class WeightUpdate(BaseModel):
    weights: str




@app.get("/get_weight")
async def get_weight():
    buffer = io.BytesIO()
    torch.save(global_model.model.state_dict(), buffer)
    buffer.seek(0)

    base64_weights = base64.b64encode(buffer.read()).decode("utf-8")
    return {"weights": base64_weights}




@app.post("/update_param")
async def update_param(data: WeightUpdate):
    buffer = io.BytesIO(base64.b64decode(data.weights))
    client_state = torch.load(buffer, map_location="cpu")

    global_model.load_state_dict(client_state)

    print("Received new weights from client!")

    return {"result": "Weights updated successfully"}

@app.on_event("startup")
async def startup_event():
    init_container()

app.include_router(router)

