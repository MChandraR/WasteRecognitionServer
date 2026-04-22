import boto3
from botocore.exceptions import NoCredentialsError, ClientError
import io
from botocore.client import Config

class S3Service:
    def __init__(self, aws_access_key, aws_secret_key, region_name='us-east-1', bucket_name = "waste-recognition-bucket"):
        """
        Inisialisasi koneksi S3 menggunakan kredensial eksplisit.
        """

        print(region_name, bucket_name)
        my_config = Config(
            signature_version='s3v4',
            region_name=region_name,
            s3={'addressing_style': 'virtual'} # Ini memaksa format bucket.s3.region...
        )
        self.bucket_name = bucket_name
        if aws_access_key and aws_secret_key:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=aws_access_key,
                aws_secret_access_key=aws_secret_key,
                region_name=region_name,
                config=my_config
            )
        else :
            print("Akses key dan secret tidak. tersedia")
            self.s3_client = boto3.client("s3", config = my_config, region_name=region_name)

    def upload_file(self, file_name, bucket, object_name=None):
        """
        Upload file ke bucket S3.
        """
        if object_name is None:
            object_name = file_name
        
        try:
            self.s3_client.upload_file(file_name, bucket, object_name)
            print(f"✅ File {file_name} berhasil diunggah ke {bucket}/{object_name}")
            return True
        except FileNotFoundError:
            print("❌ File tidak ditemukan.")
            return False
        except NoCredentialsError:
            print("❌ Kredensial tidak valid.")
            return False
        except ClientError as e:
            print(f"❌ Terjadi kesalahan: {e}")
            return False
        
    
    def upload_obj(self, buffer, bucket, object_name):
        if bucket is None : bucket = self.bucket_name
        try:
            buffer.seek(0)
            
            self.s3_client.upload_fileobj(
                buffer, 
                bucket, 
                object_name,
                ExtraArgs={"ContentType": "application/octet-stream"}
            )
            print(f"✅ Model berhasil diunggah ke s3://{bucket}/{object_name}")
            return True
        except Exception as e:
            print(f"❌ Gagal upload model ke S3: {e}")
            return False

    def download_file(self, bucket, object_name, file_name):
        """
        Download file dari bucket S3 ke lokal.
        """
        try:
            self.s3_client.download_file(bucket, object_name, file_name)
            print(f"✅ File {object_name} berhasil diunduh sebagai {file_name}")
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == "404":
                print("❌ Objek tidak ditemukan di S3.")
            else:
                print(f"❌ Terjadi kesalahan: {e}")
            return False
        
    def download_obj(self, bucket, object_name):
        try:
            buffer = io.BytesIO()
            self.s3_client.download_fileobj(bucket, object_name, buffer)
            buffer.seek(0) # Kembalikan kursor ke awal
            return buffer
        except Exception as e:
            print(f"❌ Gagal mengambil model: {e}")
            return None
        