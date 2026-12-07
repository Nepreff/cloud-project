import os
import sys

import boto3
from dotenv import load_dotenv

load_dotenv()

REQUIRED = ["STORAGE_ENDPOINT", "STORAGE_BUCKET", "STORAGE_ACCESS_KEY", "STORAGE_SECRET_KEY", "STORAGE_REGION"]


class StorageConfig:
    def __init__(self):
        missing = [name for name in REQUIRED if not os.getenv(name)]
        if missing:
            print("Не заданы переменные окружения:", ", ".join(missing))
            sys.exit(1)
        self.endpoint = os.getenv("STORAGE_ENDPOINT")
        self.bucket = os.getenv("STORAGE_BUCKET")
        self.access_key = os.getenv("STORAGE_ACCESS_KEY")
        self.secret_key = os.getenv("STORAGE_SECRET_KEY")
        self.region = os.getenv("STORAGE_REGION")


cfg = StorageConfig()
client = boto3.client(
    "s3",
    endpoint_url=cfg.endpoint,
    aws_access_key_id=cfg.access_key,
    aws_secret_access_key=cfg.secret_key,
    region_name=cfg.region,
)

existing = [b["Name"] for b in client.list_buckets().get("Buckets", [])]
if cfg.bucket not in existing:
    client.create_bucket(Bucket=cfg.bucket)
    print("Создан bucket:", cfg.bucket)

client.upload_file(
    "uploads/matches.csv", cfg.bucket, "lab9/matches.csv",
    ExtraArgs={"Metadata": {"author": "rio", "lab": "9"}},
)
print("Файл успешно загружен")

print("Объекты с префиксом lab9/:")
for obj in client.list_objects_v2(Bucket=cfg.bucket, Prefix="lab9/").get("Contents", []):
    print(" -", obj["Key"], obj["Size"], "байт")

head = client.head_object(Bucket=cfg.bucket, Key="lab9/matches.csv")
print("Метаданные:", head["Metadata"])

client.download_file(cfg.bucket, "lab9/matches.csv", "uploads/downloaded_matches.csv")
print("Файл успешно получен")
