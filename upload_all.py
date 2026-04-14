import oss2, os, time
from dotenv import load_dotenv

# Load environment variables (AK/SK, endpoint, bucket name)
load_dotenv(dotenv_path="/root/projects/cloud_dw/.env")

# Initialize OSS authentication
auth = oss2.Auth(
    os.getenv("ALIYUN_ACCESS_KEY_ID"),
    os.getenv("ALIYUN_ACCESS_KEY_SECRET")
)

# Initialize OSS bucket client
bucket = oss2.Bucket(
    auth,
    os.getenv("OSS_ENDPOINT"),
    os.getenv("OSS_BUCKET_NAME")
)

# Local TPC-DS data directory
data_dir = "/mnt/d/tpcds_data/10GB"

# Collect all .dat files and sort by file size (small files first for stability)
all_files = []
for f in os.listdir(data_dir):
    if f.endswith(".dat"):
        full_path = os.path.join(data_dir, f)
        all_files.append((os.path.getsize(full_path), f))

all_files.sort()

print(f"Total files to upload: {len(all_files)}\n")

# Upload files sequentially
for size_bytes, filename in all_files:
    table_name = filename.replace(".dat", "")
    local_file = os.path.join(data_dir, filename)
    oss_key = f"raw/tpcds/{table_name}/{filename}"
    size_mb = size_bytes / 1024 / 1024

    # Skip if file already exists in OSS (idempotent upload)
    if bucket.object_exists(oss_key):
        print(f"Skip existing file: {filename} ({size_mb:.1f} MB)")
        continue

    print(f"Uploading: {filename} ({size_mb:.1f} MB)...")
    start = time.time()

    # Resumable multipart upload for large files
    oss2.resumable_upload(
        bucket,
        oss_key,
        local_file,
        store=oss2.ResumableStore(root="/tmp/oss_checkpoint"),
        multipart_threshold=50 * 1024 * 1024,
        part_size=50 * 1024 * 1024,
        num_threads=1
    )

    elapsed = time.time() - start
    print(f"Completed in {elapsed/60:.1f} minutes")

# Final summary of uploaded objects
print("\n========== Upload Summary ==========")

total_mb = 0
count = 0

for obj in oss2.ObjectIterator(bucket, prefix="raw/tpcds/"):
    mb = obj.size / 1024 / 1024
    total_mb += mb
    count += 1
    print(f"{obj.key.split('/')[-1]:45s} {mb:8.1f} MB")

print(f"\nTotal files: {count}, Total size: {total_mb/1024:.2f} GB")