from google_auth_oauthlib.flow import InstalledAppFlow

# Pastikan file JSON OAuth Client ID Anda ada di folder yang sama
flow = InstalledAppFlow.from_client_secrets_file(
    'secret.json', 
    scopes=['https://www.googleapis.com/auth/drive']
)

# Ini akan membuka browser. Login dengan akun Google Drive Anda.
creds = flow.run_local_server(port=0)

print("\n=== SIMPAN DATA INI KE .ENV SERVER ANDA ===")
print(f"REFRESH_TOKEN={creds.refresh_token}")
print(f"CLIENT_ID={creds.client_id}")
print(f"CLIENT_SECRET={creds.client_secret}")