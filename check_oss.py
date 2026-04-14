import os
import oss2
from dotenv import load_dotenv

# =========================================================
# Load environment variables from .env file
# =========================================================
load_dotenv("/root/projects/cloud_dw/.env")

ak = os.getenv("ALIYUN_ACCESS_KEY_ID")
sk = os.getenv("ALIYUN_ACCESS_KEY_SECRET")
endpoint = os.getenv("OSS_ENDPOINT")
bucket_name = os.getenv("OSS_BUCKET_NAME")

# =========================================================
# Debug: verify whether credentials and config are loaded
# =========================================================
print("AK exists:", bool(ak))
print("SK exists:", bool(sk))
print("endpoint:", endpoint)
print("bucket:", bucket_name)

# =========================================================
# Initialize OSS authentication and bucket client
# =========================================================
auth = oss2.Auth(ak, sk)
bucket = oss2.Bucket(auth, endpoint, bucket_name)

# =========================================================
# Iterate through all objects under OSS prefix "raw/"
# and calculate total file size
# =========================================================
total = 0
cnt = 0

for obj in oss2.ObjectIterator(bucket, prefix="raw/"):
    print(obj.key, obj.size)
    total += obj.size
    cnt += 1

# =========================================================
# Summary statistics
# =========================================================
print("\nTotal files:", cnt)
print("Total size (GB):", total / 1024 / 1024 / 1024)