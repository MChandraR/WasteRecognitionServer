import torch
from torch import nn
import torchvision.transforms as transforms
from PIL import Image
import json
from torchvision import models
from app.utils.DateTimeUtil import get_current_timestamp
from torch.utils.mobile_optimizer import optimize_for_mobile

class GlobalModel():
    def __init__(self):
        # self.model = models.efficientnet_b0(pretrained=True)
        # self.num_ftrs = self.model.classifier[1].in_features
        # self.model.classifier[1] = nn.Linear(self.num_ftrs, 6)  # mis
        # self.model.load_state_dict(torch.load("model/default/model.pth", map_location=torch.device('cpu')))
        self.model = torch.load("model/model.pth", map_location=torch.device('cpu'), weights_only=False)
        self.model.eval()

        # torch.save(self.model, "model/model.pth")
        # self.saveModelForMobileInterpreter()
        # self.saveClassifierParams()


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

    def FederatedAveraging(self, client_state_dict):
        print("Memulai Federated Averaging...")
        total_sample = sum([num_sample for _, num_sample in client_state_dict])
        if total_sample == 0: return False
        averaged_state_dict = client_state_dict[0][0]

        new_global_state_dict = self.model.state_dict()

        for key in averaged_state_dict.keys():
            weight_sum = None 

            for client_dict, num_sample in client_state_dict:
                param = client_dict[key].to("cpu")
                weight_param = param * num_sample

                if weight_sum is None:
                    weight_sum = weight_param
                else:
                    weight_sum += weight_param

            averaged_param = weight_sum / total_sample
            new_global_state_dict[key] = averaged_param

        self.model.load_state_dict(new_global_state_dict)
        self.model.eval()

        torch.save(self.model, f'model/model.pth')

        
        self.saveModelForMobileInterpreter()
        self.saveClassifierParams()

        return True
    
    def saveModelForMobileInterpreter(self):
        mobile_model = torch.jit.script(torch.load(f'model/model.pth', map_location=torch.device('cpu'), weights_only=False))
        optimized_mobile_model = optimize_for_mobile(mobile_model)
        
        optimized_mobile_model._save_for_lite_interpreter(f'model/global_model.ptl')

    def saveClassifierParams(self):
        mobile_state_dict = self.model.state_dict()

        mobile_weights = mobile_state_dict["classifier.1.weight"].tolist()
        mobile_bias = mobile_state_dict["classifier.1.bias"].tolist()
        
        with open("model/classifier_params.json", "w") as f:
            json.dump({"weights": mobile_weights, "bias": mobile_bias}, f)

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