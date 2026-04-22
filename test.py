import torch

model = torch.load("model.pth", weights_only=False)
modelb = torch.load("best_model_state.pth", weights_only=False)

model.load_state_dict(modelb)
torch.save(model,"full.pth")  