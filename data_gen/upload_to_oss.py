# ============================================================
# File: data_gen/upload_to_oss.py
# Purpose: Batch upload local TPC-DS .dat files to Alibaba Cloud OSS
# Environment: WSL Python, requires oss2, python-dotenv, tqdm
# Run: python data_gen/upload_to_oss.py
#
# Notes:
#   - Uses multipart upload with resumable support (required for large files)
#   - 10GB dataset upload time depends on bandwidth (30min ~ 2 hours)
#   - OSS directory structure after upload:
#     oss://your-bucket/raw/tpcds/store_sales/store_sales.dat
#     oss://your-bucket/raw/tpcds/web_sales/web_sales.dat
#     ...
# ============================================================

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import oss2
from tqdm import tqdm

load_dotenv()

# ============================================================
# Load configuration from environment variables
# ============================================================
ACCESS_KEY_ID     = os.getenv("ALIYUN_ACCESS_KEY_ID")
ACCESS_KEY_SECRET = os.getenv("ALIYUN_ACCESS_KEY_SECRET")
BUCKET_NAME       = os.getenv("OSS_BUCKET_NAME")
ENDPOINT          = os.getenv("OSS_ENDPOINT")
RAW_PREFIX        = os.getenv("OSS_RAW_DATA_PREFIX", "raw/tpcds/")
LOCAL_DATA_PATH   = os.getenv("LOCAL_DATA_PATH", "/tmp/tpcds_data")
SCALE_FACTOR      = os.getenv("TPCDS_SCALE_FACTOR", "10")

# TPC-DS priority tables (fact tables first due to interview importance)
PRIORITY_TABLES = [
    "store_sales",      # Fact table (largest, ~280M rows)
    "web_sales",        # Fact table
    "catalog_sales",    # Fact table
    "customer",         # Dimension table
    "item",             # Dimension table
    "date_dim",         # Dimension table
    "store",            # Dimension table
]


class OSSUploader:
    """
    Alibaba Cloud OSS batch uploader
    Supports multipart upload and progress tracking
    """

    def __init__(self):
        # Initialize OSS connection

        # Create auth object
        # auth = oss2.Auth(ACCESS_KEY_ID, ACCESS_KEY_SECRET)

        # Create bucket object
        # self.bucket = oss2.Bucket(auth, ENDPOINT, BUCKET_NAME)

        # Test connection by listing bucket objects
        # self.bucket.list_objects(prefix="", max_keys=1)
        # If success: print "OSS connection successful"
        # If failed: raise exception

        pass

    def upload_file(self, local_path: str, oss_key: str) -> bool:
        """
        Upload a single file to OSS

        Auto strategy:
        - <100MB: simple upload
        - >=100MB: multipart upload (resumable)

        Args:
            local_path: local file path
            oss_key: target OSS path (relative to bucket root)

        Returns:
            True if success, False otherwise
        """

        file_size = os.path.getsize(local_path)
        file_size_mb = file_size / 1024 / 1024

        # Choose upload strategy based on file size

        if file_size_mb < 100:
            # Simple upload (small files)
            # self.bucket.put_object_from_file(oss_key, local_path)
            pass
        else:
            # Multipart upload (large files, TPC-DS fact tables are GB-level)

            # Recommended approach: oss2 resumable upload
            # oss2.resumable_upload(
            #     self.bucket,
            #     oss_key,
            #     local_path,
            #     multipart_threshold=100*1024*1024,
            #     part_size=10*1024*1024,
            #     num_threads=4
            # )
            pass

        # Verify upload success
        # self.bucket.object_exists(oss_key)

        pass

    def upload_table(self, table_name: str) -> dict:
        """
        Upload a single table to OSS
        Target path: raw/tpcds/{table_name}/{table_name}.dat
        """

        local_file = os.path.join(
            LOCAL_DATA_PATH, f"{SCALE_FACTOR}GB", f"{table_name}.dat"
        )

        if not os.path.exists(local_file):
            print(f"File not found, skipped: {local_file}")
            return {"table": table_name, "status": "skipped", "size_mb": 0}

        oss_key = f"{RAW_PREFIX}{table_name}/{table_name}.dat"
        file_size_mb = os.path.getsize(local_file) / 1024 / 1024

        print(f"Uploading {table_name}.dat ({file_size_mb:.1f} MB) → oss://{BUCKET_NAME}/{oss_key}")

        # Call upload function here

        pass

    def upload_all_priority_tables(self):
        """
        Upload all priority tables in order
        """

        print(f"Start uploading TPC-DS {SCALE_FACTOR}GB dataset to OSS...")
        print(f"Target: oss://{BUCKET_NAME}/{RAW_PREFIX}")
        print(f"Total tables: {len(PRIORITY_TABLES)}\n")

        results = []
        total_size = 0

        # Iterate tables with progress bar
        # for table in tqdm(PRIORITY_TABLES, desc="Uploading"):

        # Print summary after upload
        # Example:
        # ============ Upload Summary ============
        # ✔ store_sales: success (2847.3 MB)
        # ✔ web_sales: success (843.2 MB)
        # ...
        # Total: X tables, XX.X GB

        pass


# ============================================================
# Entry point
# ============================================================
if __name__ == "__main__":
    uploader = OSSUploader()
    uploader.upload_all_priority_tables()