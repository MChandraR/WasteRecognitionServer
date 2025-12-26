import torch
from torch import nn
import torchvision.transforms as transforms
from PIL import Image
import json
from torchvision import models

class GlobalModel():
    def __init__(self):
        self.model = models.efficientnet_b0(pretrained=True)
        self.num_ftrs = self.model.classifier[1].in_features
        self.model.classifier[1] = nn.Linear(self.num_ftrs, 6)  # mis
        self.model.load_state_dict(torch.load("model.pth", map_location=torch.device('cpu')))
        self.model.eval()

        # torch.save(self.model, "global_model.pth")

        # # Pisahkan backbone (tanpa classifier)
        # print(self.model.avgpool)
        # self.backbone = nn.Sequential(self.model.features, self.model.avgpool)
        # scripted_backbone = torch.jit.script(self.backbone)
        # scripted_backbone._save_for_lite_interpreter("backbone.ptl")

        # # Simpan classifier param
        # state = self.model.state_dict()
        # weights = state["classifier.1.weight"].tolist()  # [6, 1280]
        # bias = state["classifier.1.bias"].tolist()       # [6]
        # with open("classifier_params.json", "w") as f:
        #     json.dump({"weight": weights, "bias": bias}, f)

        # print("✅ Exported: backbone.ptl + classifier_params.json")

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),   # ukuran sesuai model
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                std=[0.229, 0.224, 0.225])
        ])


   

    def predict(self, img_t):
        # Load gambar
        img = Image.open("test.jpg").convert("RGB")
        img_t = self.transform(img).unsqueeze(0)

        with torch.no_grad():
            output = self.model(img_t)
            _, predicted = torch.max(output, 1)

        label = ["glass", "paper", "cardboard", "plastic", "metal", "trash"]

        print("Predicted class index:", predicted.item(), "Label:", label[predicted.item()])


GlobalModel()