import io, base64, torch
from app.core.container import container
from app.models.WeightUpdateModel import WeightUpdate


class GlobalModelController:
    async def get_weight():
        buffer = io.BytesIO()
        torch.save(container.global_model.model.state_dict(), buffer)
        buffer.seek(0)

        base64_weights = base64.b64encode(buffer.read()).decode("utf-8")
        return {"weights": base64_weights}


    async def update_param(data: WeightUpdate):
        buffer = io.BytesIO(base64.b64decode(data.weights))
        client_state = torch.load(buffer, map_location="cpu")

        container.global_model.load_state_dict(client_state)

        print("Received new weights from client!")

        return {"result": "Weights updated successfully"}