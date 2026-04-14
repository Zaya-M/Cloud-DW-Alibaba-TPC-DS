import oss2
import os

# 读取 .env
with open(".env") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            os.environ[k] = v

auth = oss2.Auth(
    os.getenv("ALIYUN_ACCESS_KEY_ID"),
    os.getenv("ALIYUN_ACCESS_KEY_SECRET")
)

bucket = oss2.Bucket(
    auth,
    os.getenv("OSS_ENDPOINT"),
    os.getenv("OSS_BUCKET_NAME")
)

bucket.put_object("test/hello.txt", b"hello from zaya")

print("OSS连接成功")
print(bucket.get_object("test/hello.txt").read().decode())
