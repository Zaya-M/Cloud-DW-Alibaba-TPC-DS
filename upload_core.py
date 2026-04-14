import oss2, os
from dotenv import load_dotenv

load_dotenv()

auth = oss2.Auth(
    os.getenv("ALIYUN_ACCESS_KEY_ID"),
    os.getenv("ALIYUN_ACCESS_KEY_SECRET")
)
bucket = oss2.Bucket(
    auth,
    os.getenv("OSS_ENDPOINT"),
    os.getenv("OSS_BUCKET_NAME")
)

# 测试连接
print("Bucket名：", os.getenv("OSS_BUCKET_NAME"))

# 列出已有文件
print("已有文件：")
for obj in oss2.ObjectIterator(bucket, prefix="raw/"):
    print(" -", obj.key)

# 上传store_sales（分片上传，支持断点续传）
print("\n开始上传 store_sales.dat (3.7GB)...")
oss2.resumable_upload(
    bucket,
    "raw/tpcds/store_sales/store_sales.dat",
    "/mnt/d/tpcds_data/10GB/store_sales.dat",
    multipart_threshold=100*1024*1024,
    part_size=100*1024*1024,
    num_threads=3
)
print("store_sales 上传完成！")

# 验证
print("验证：", bucket.object_exists("raw/tpcds/store_sales/store_sales.dat"))
