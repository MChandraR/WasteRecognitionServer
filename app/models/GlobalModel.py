import torch
from torch import nn
from PIL import Image
from torchvision import models
from app.utils.DateTimeUtil import get_current_timestamp
from torch.utils.mobile_optimizer import optimize_for_mobile
from app.utils.DatasetUtil import dataset_loader
from sklearn.metrics import confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from app.services.S3_service import S3Service
from app.services.ClassifierParamService import ClassifierParamService
from app.models.domain.ClassifierParamModel import ClassifierParamModel
import asyncio
import io
import tempfile

class GlobalModel():
    def __init__(self, classifierParamService : ClassifierParamService, s3_service : S3Service = None ):
        self.backboneBuffer = None
        self.s3_service = s3_service
        self.classifierParamService = classifierParamService
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

        model_source = s3_service.download_obj(bucket=s3_service.bucket_name, object_name="models/model.pth") if s3_service is not None else "model/model.pth"
        self.model = torch.load(model_source, map_location=device, weights_only=False)
        self.model.eval()
        # self.backboneBuffer = self.getBackboneModdel()

        # self.saveTorchModel()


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

        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self.saveClassifierParams())
        except RuntimeError: 
            asyncio.run(self.saveClassifierParams())
        return True  

    def saveTorchModel(self, object_name="models/model.pth"):
        if self.s3_service is None : 
            torch.save(self.model, f'model/model.pth')
        else:
            buffer = io.BytesIO()
            torch.save(self.model, buffer)
            self.s3_service.upload_obj(buffer=buffer , bucket=self.s3_service.bucket_name, object_name=object_name)

    async def saveClassifierParams(self):
        mobile_state_dict = self.model.state_dict()

        mobile_weights = mobile_state_dict["classifier.1.weight"].tolist()
        mobile_bias = mobile_state_dict["classifier.1.bias"].tolist()

        await self.classifierParamService.createNewClassifierParam(
            ClassifierParamModel(weights=mobile_weights, bias=mobile_bias)
        )


    def saveBackboneModel(self):
        self.backbone = nn.Sequential(self.model.features, self.model.avgpool)
        scripted_backbone = torch.jit.script(self.backbone)
        
        with tempfile.NamedTemporaryFile(suffix=".ptl", delete=True) as tmp:
            temp_path = tmp.name
            
            scripted_backbone._save_for_lite_interpreter(temp_path)
            
            if self.s3_service:
                with open(temp_path, 'rb') as f:
                    self.s3_service.s3_client.upload_fileobj(
                        f,
                        self.s3_service.bucket_name,
                        "models/backbone.ptl", 
                        ExtraArgs={"ContentType": "application/octet-stream"}
                    )
                print("✅ Backbone model (.ptl) berhasil diunggah ke S3.")
            else:
                scripted_backbone._save_for_lite_interpreter("model/backbone.ptl")
                print("⚠️ S3 Service tidak tersedia, file tidak diunggah.")


    def getBackboneModdel(self):
        if self.backboneBuffer : 
            self.backboneBuffer.seek(0)
            return self.backboneBuffer
        if self.s3_service:
            buffer = self.s3_service.download_obj(self.s3_service.bucket_name, "models/backbone.ptl")
            buffer.seek(0)
            return buffer
        return None


    def evaluateModel(self):
        self.model.eval()
        dataloader = dataset_loader("dataset", batch_size=100, img_size=224, shuffle=False, num_workers=10, mode="test")[0]["test"]
        loss_fn = nn.CrossEntropyLoss()
        
        device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
        print(f"Using device: {device} for evaluation")
        
        model = self.model.to(device)

        count = 0
        total_accuracy = 0.0

        all_preds = []
        all_targets = []

        with torch.no_grad():
            for data, target in dataloader:
                count += 1
                print(f"Evaluating batch {count}...")
                data = data.to(device)
                target = target.to(device)
                
                output = model(data)
                loss = loss_fn(output, target)                
                preds = output.argmax(dim=1)
                
                all_preds.extend(preds.cpu().numpy())
                all_targets.extend(target.cpu().numpy())
                
                accuracy = (preds == target).float().mean().item()
                total_accuracy += accuracy
                print(accuracy)
                    
        final_accuracy = total_accuracy / count if count > 0 else 0.0
        cm = confusion_matrix(all_targets, all_preds)
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title('Confusion Matrix Evaluasi Model')
        plt.ylabel('Label Asli (True Label)')
        plt.xlabel('Prediksi Model (Predicted Label)')
        plt.tight_layout()
        
        # Simpan gambar atau tampilkan langsung
        plt.savefig('confusion_matrix.png') 
        
        return {
            "accuracy": final_accuracy,
            "confusion_matrix": cm.tolist(), # Opsional: kembalikan sebagai list jika butuh datanya
            "timestamp": get_current_timestamp() # Asumsi fungsi ini sudah Anda definisikan sebelumnya
        }
        


    def predict(self, img_t):
        # Load gambar
        img = Image.open("test.jpg").convert("RGB")
        img_t = self.transform(img).unsqueeze(0)

        with torch.no_grad():
            output = self.model(img_t)
            _, predicted = torch.max(output, 1)

        label = ["glass", "paper", "cardboard", "plastic", "metal", "trash"]

        print("Predicted class index:", predicted.item(), "Label:", label[predicted.item()])


# GlobalModel()