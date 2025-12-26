import torch
import json
from GlobalModel import GlobalModel


model = torch.jit.script(torch.load("global_model.pth", map_location="cpu", weights_only=False))

from torch.utils.mobile_optimizer import optimize_for_mobile
optimized_model = optimize_for_mobile(model)

# 4️⃣ Simpan ke format .ptl
optimized_model._save_for_lite_interpreter("model.ptl")

state = model.state_dict()

weights = state['classifier.1.weight'].tolist()
bias = state['classifier.1.bias'] .tolist()

with open("classifier_params.json", "w") as f:
    json.dump({"weight": weights, "bias": bias}, f)