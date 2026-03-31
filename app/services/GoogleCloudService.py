from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

class GoogleCloudService:
    def __init__(self, client_id, client_secret, refresh_token, folder_id):
        self.folder_id = folder_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token

    def authenticate_drive(self):
        credentials = Credentials(
            token=None,
            refresh_token=self.refresh_token,
            token_uri='https://oauth2.googleapis.com/token',
            client_id=self.client_id,
            client_secret=self.client_secret
        )

        return build('drive', 'v3', credentials=credentials)

    def upload_to_drive(self, file_path, file_name):
        try:
            service = self.authenticate_drive()
            file_metadata = {'name': file_name}
            if self.folder_id:
                file_metadata['parents'] = [self.folder_id]
            media = MediaFileUpload(file_path, resumable=True)
            file = service.files().create(body=file_metadata, media_body=media, fields='id', supportsAllDrives=True).execute()
            return file.get('id')
        except Exception as e:
            print(f"Error uploading file to Google Drive: {e}")
            return None