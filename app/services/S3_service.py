import boto3
from botocore.exceptions import NoCredentialsError, ClientError
import io
from botocore.client import Config
import os
from pathlib import Path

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
        
    def download_directory(self, s3_folder, local_dir, bucket=None):
        """
        Mendownload semua file dari folder S3 ke direktori lokal secara rekursif.
        """
        if bucket is None:
            bucket = self.bucket_name
        
        try:
            # Pastikan folder lokal ada
            Path(local_dir).mkdir(parents=True, exist_ok=True)
            
            # Paginator digunakan jika file dalam folder sangat banyak (>1000)
            paginator = self.s3_client.get_paginator('list_objects_v2')
            operation_parameters = {'Bucket': bucket, 'Prefix': s3_folder}
            
            print(f"📂 Memulai download dari s3://{bucket}/{s3_folder} ke {local_dir}...")
            
            file_count = 0
            for page in paginator.paginate(**operation_parameters):
                if 'Contents' not in page:
                    print("⚠️ Folder kosong atau tidak ditemukan.")
                    return False

                for obj in page['Contents']:
                    s3_key = obj['Key']
                    
                    # Abaikan jika key adalah folder itu sendiri (diakhiri '/')
                    if s3_key.endswith('/'):
                        continue
                    
                    # Tentukan path lokal (menjaga struktur sub-folder)
                    relative_path = os.path.relpath(s3_key, s3_folder)
                    local_file_path = os.path.join(local_dir, relative_path)
                    
                    # Buat sub-direktori lokal jika ada
                    os.makedirs(os.path.dirname(local_file_path), exist_ok=True)
                    
                    # Download file
                    self.s3_client.download_file(bucket, s3_key, local_file_path)
                    print(f"  - Diunduh: {s3_key}")
                    file_count += 1

            print(f"✅ Selesai! {file_count} file berhasil diunduh ke {local_dir}.")
            return True

        except Exception as e:
            print(f"❌ Gagal mendownload folder: {e}")
            return False

    def copy_object(self, source_key, dest_key, source_bucket=None, dest_bucket=None):
        """
        Menyalin objek S3 dari satu lokasi/nama ke lokasi/nama baru (bisa dalam bucket yang sama atau berbeda).
        """
        if source_bucket is None: source_bucket = self.bucket_name
        if dest_bucket is None: dest_bucket = self.bucket_name

        try:
            copy_source = {
                'Bucket': source_bucket,
                'Key': source_key
            }
            
            self.s3_client.copy_object(
                CopySource=copy_source,
                Bucket=dest_bucket,
                Key=dest_key
            )
            print(f"✅ Objek berhasil disalin dari s3://{source_bucket}/{source_key} ke s3://{dest_bucket}/{dest_key}")
            return True
        except ClientError as e:
            print(f"❌ Kesalahan S3 saat menyalin objek: {e}")
            return False
        except Exception as e:
            print(f"❌ Gagal menyalin objek: {e}")
            return False

    def move_directory(self, source_prefix: str, dest_prefix: str, bucket=None) -> int:
        """
        Memindahkan seluruh objek dari source_prefix ke dest_prefix di bucket S3.
        """
        if bucket is None:
            bucket = self.bucket_name

        source_prefix = source_prefix.rstrip("/") + "/"
        dest_prefix = dest_prefix.rstrip("/") + "/"

        paginator = self.s3_client.get_paginator("list_objects_v2")
        moved_count = 0
        keys_to_delete = []

        for page in paginator.paginate(Bucket=bucket, Prefix=source_prefix):
            for obj in page.get("Contents", []):
                s3_key = obj["Key"]
                if s3_key.endswith("/"):
                    continue

                relative_key = s3_key[len(source_prefix):]
                dest_key = f"{dest_prefix}{relative_key}"
                if not self.copy_object(s3_key, dest_key, bucket, bucket):
                    raise RuntimeError(f"Gagal menyalin {s3_key} ke {dest_key}")
                keys_to_delete.append({"Key": s3_key})
                moved_count += 1

        # Hapus objek asal secara batch (maks 1000 per request)
        for i in range(0, len(keys_to_delete), 1000):
            batch = keys_to_delete[i : i + 1000]
            self.s3_client.delete_objects(Bucket=bucket, Delete={"Objects": batch})

        return moved_count

    def reset_models_from_default(self, bucket=None) -> bool:
        """
        Menyalin base_model.pth -> models/model.pth dan backbone.ptl -> models/backbone.ptl dari folder default/.
        """
        if bucket is None:
            bucket = self.bucket_name

        ok_model = self.copy_object("default/base_model.pth", "models/model.pth", bucket, bucket)
        ok_backbone = self.copy_object("default/backbone.ptl", "models/backbone.ptl", bucket, bucket)
        return ok_model and ok_backbone
