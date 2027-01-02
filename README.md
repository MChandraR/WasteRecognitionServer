# ♻️ WasteRecognitionServer

A backend server for **waste recognition / classification**, built on **Federated Learning**, using **FastAPI** and **PyTorch**. This server acts as the central coordinator (*global server*) that distributes a backbone model to client devices, collects locally-trained results from each client, and merges them back into a single global model using the **Federated Averaging (FedAvg)** algorithm.

## 📌 About The Project

This project supports an **on-device training** scenario, where a waste classification model is trained in a distributed manner across many devices (e.g. a mobile app) without ever sending raw user data to the server. The server only stores and aggregates the **weights/parameters** produced by each client's local training.

Waste classes recognized by the model:
- Glass
- Paper
- Cardboard
- Plastic
- Metal
- Trash (other)

### Model Architecture

The model uses a *transfer learning* approach with an **EfficientNet** backbone:
- **Backbone** (feature extractor) — frozen and distributed to clients as a **TorchScript Lite (`.ptl`)** file so it can run on mobile devices.
- **Classifier head** — the part trained locally by each client, then sent back to the server to be merged via FedAvg.

## ✨ Key Features

- **Authentication & User Management** — registration, login, and user data management based on JWT (`python-jose`, `passlib`).
- **Model Distribution** — endpoints to download the backbone model (`.ptl`) and the latest classifier parameters to clients.
- **Federated Averaging** — the server receives weight updates from many clients and merges them into a new global model, weighted by each client's sample count.
- **Training Session Management** — tracks status, progress, participant count, and labels distributed for each training session.
- **Model Evaluation** — computes accuracy and confusion matrix of the global model against a test dataset.
- **Dataset Upload** — endpoint for uploading dataset images/files via multipart file upload.
- **Flexible Storage** — supports storing models/objects on **AWS S3** or **Google Drive**, plus **MongoDB** for user, session, and model parameter metadata.
- **Serverless Ready** — includes a **Mangum** handler to run on **AWS Lambda**, in addition to a regular local server mode with **Uvicorn**.

## 🛠️ Tech Stack

| Category | Technology |
|---|---|
| API Framework | FastAPI, Uvicorn, Mangum (AWS Lambda adapter) |
| Machine Learning | PyTorch, Torchvision, scikit-learn, EfficientNet |
| Database | MongoDB (PyMongo) |
| Authentication | python-jose (JWT), passlib, argon2 |
| Cloud Storage | AWS S3 (boto3), Google Drive API |
| Visualization | Matplotlib, Seaborn |
| Deployment | Docker (local mode & AWS Lambda) |

## 📂 Project Structure

```
WasteRecognitionServer/
├── app/
│   ├── main.py                  # FastAPI entry point + Lambda handler
│   ├── api/
│   │   ├── router.py            # Registers all routes
│   │   ├── error.py             # Global error handlers
│   │   └── route/               # Endpoint definitions per module
│   ├── controller/               # Bridges requests <-> services
│   ├── services/                 # Business logic (MongoDB, S3, Google Drive, etc.)
│   ├── repositories/              # Data access layer
│   ├── models/                    # Domain models & request/response schemas
│   ├── core/                       # Auth, security, dependency injection
│   └── utils/                      # Helpers (dataset loader, tensor, confusion matrix, etc.)
├── model/                        # Backbone model (.ptl) & classifier parameters
├── unit_test/                    # API unit tests
├── train.py                      # Initial (server-side) model training script
├── test.py                       # Utility script to merge model state_dicts
├── plot.py                       # Script for plotting training results
├── cred.py                       # Script to generate a Google OAuth refresh token
├── Dockerfile                    # Docker image for AWS Lambda (Python 3.13)
├── DockerLambda                  # Docker image for AWS Lambda (Python 3.11)
├── DockerLocal                   # Docker image for running the server locally
└── requirements.txt              # Python dependency list
```

## 🚀 Installation & Running Locally

### Prerequisites
- Python 3.11+
- MongoDB (local or Atlas)
- (Optional) AWS S3 and/or Google Drive API account for model storage

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/MChandraR/WasteRecognitionServer.git
   cd WasteRecognitionServer
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Create a `.env` file in the project root with the following variables:
   ```env
   # MongoDB
   MONGO_URI=mongodb://localhost:27017
   MONGO_DB_NAME=waste_recognition

   # JWT
   SECRET_KEY=your_secret_key
   ALGORITHM=HS256

   # AWS S3 (optional)
   AWS_ACCESS_KEY=your_aws_access_key
   AWS_SECRET_ACCESS_KEY=your_aws_secret_key
   AWS_REGION_NAME=your_aws_region

   # Google Drive (optional)
   GCP_CLIENT_ID=your_gcp_client_id
   GCP_CLIENT_SECRET=your_gcp_client_secret
   REFRESH_TOKEN=your_refresh_token
   DRIVE_FOLDER_ID=your_drive_folder_id
   ```

   > 💡 To obtain a Google Drive `REFRESH_TOKEN`, run `python cred.py` (requires a `secret.json` file from Google Cloud Console), then copy the printed values into `.env`.

4. **Run the server**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

   The server will run at `http://localhost:8000`, with auto-generated Swagger docs available at `http://localhost:8000/docs`.

## 🐳 Running with Docker

### Local Mode
```bash
docker build -f DockerLocal -t waste-recognition-server .
docker run -p 8000:8000 --env-file .env waste-recognition-server
```

### AWS Lambda Mode
```bash
docker build -f Dockerfile -t waste-recognition-lambda .
```
This image is based on `public.ecr.aws/lambda/python`, with `app.main.handler` as its handler, ready to be pushed to Amazon ECR and run as a Lambda function (e.g. behind API Gateway).

## 📡 API Endpoint Summary

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/login` | User login |
| `POST` | `/api/auth/register` | Register a new user |
| `GET`  | `/api/users` | Get all user data |
| `GET`  | `/api/users/count` | Count users |
| `GET`  | `/api/users/{user_id}` | Get user data by ID |
| `PUT`  | `/api/users` | Update user data |
| `DELETE` | `/api/users` | Delete user data |
| `GET`  | `/api/model/download` | Download the backbone model (`.ptl`) |
| `GET`  | `/api/model/classifier/weight` | Get the current classifier parameters |
| `GET`  | `/api/model/classifier/save_param` | Save classifier parameters from the global model |
| `POST` | `/api/model/weight` | Submit a weight update from a client (for FedAvg) |
| `GET`  | `/api/model/weights` | List all collected weights |
| `GET`  | `/api/model/update` | Run Federated Averaging & update the global model |
| `GET`  | `/api/model/info` | Get info about the current global model |
| `GET`  | `/api/model/evaluate` | Evaluate the global model (accuracy & confusion matrix) |
| `GET`  | `/api/model/evaluation` | Get historical model evaluation data |
| `POST` | `/api/dataset` | Upload a dataset file |
| `GET`  | `/api/training` | List training sessions |
| `GET`  | `/api/training/status` | Get current training session status |
| `GET`  | `/api/training/progress` | Get training session progress |
| `GET`  | `/api/training/label` | Get the label distributed for training |
| `GET`  | `/api/training/count` | Get the total number of training sessions |
| `GET`  | `/api/training/ready` | Get the number of clients ready for averaging |
| `GET`  | `/sessions` | List all session data |

> Most endpoints require an `Authorization: Bearer <token>` header obtained from the login process.

## 🧪 Testing

API unit tests are available in the `unit_test/` folder. Run them with:
```bash
python -m unit_test.main
```

## 🧠 Initial (Server-Side) Model Training

The `train.py` script is used to train the initial model (before it's distributed as the federated backbone) using a local dataset, complete with data augmentation, training, and evaluation using scikit-learn's `classification_report` and `confusion_matrix`. Training results are visualized with `plot.py`.

## 📄 License

No official license has been specified for this project yet. Please contact the repository owner for further usage information.

## 👤 Author

**MChandraR** — [github.com/MChandraR](https://github.com/MChandraR)
