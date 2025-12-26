import torch
m = torch.jit.load("efficientnet.ptl", map_location="cpu")
print(m)