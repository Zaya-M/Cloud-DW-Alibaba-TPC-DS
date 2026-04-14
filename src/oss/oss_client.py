# ============================================================
# File: src/oss/oss_client.py
# ============================================================

import os
import oss2
from tqdm import tqdm

from src.utils.config import AliyunConfig
from src.utils.logger import get_logger

logger = get_logger(__name__)


class OSSClient:
    """
    Aliyun OSS client wrapper
    """

    def __init__(self):
        AliyunConfig.validate()

        try:
            auth = oss2.Auth(
                AliyunConfig.ACCESS_KEY_ID,
                AliyunConfig.ACCESS_KEY_SECRET,
            )

            self.bucket = oss2.Bucket(
                auth,
                AliyunConfig.OSS_ENDPOINT,
                AliyunConfig.OSS_BUCKET,
            )

            # Test connection
            self.bucket.get_bucket_info()

            logger.info(f"[OSS] Connected successfully: {AliyunConfig.OSS_BUCKET}")

        except Exception as e:
            logger.error(f"[OSS] Connection failed: {e}")
            raise

    def upload_file(self, local_path: str, oss_key: str, show_progress: bool = True) -> bool:
        """
        Upload a file to OSS with multipart support
        """

        if not os.path.exists(local_path):
            raise FileNotFoundError(f"Local file not found: {local_path}")

        file_size = os.path.getsize(local_path)

        logger.info(
            f"[OSS] Upload start: {local_path} → {oss_key} "
            f"({file_size / 1024 / 1024:.2f} MB)"
        )

        try:

            if show_progress:

                def progress_callback(consumed_bytes, total_bytes):
                    percent = consumed_bytes / total_bytes * 100
                    print(f"\rUpload progress: {percent:.2f}%", end="")

            else:
                progress_callback = None

            oss2.resumable_upload(
                self.bucket,
                oss_key,
                local_path,
                multipart_threshold=100 * 1024 * 1024,
                part_size=10 * 1024 * 1024,
                num_threads=4,
                progress_callback=progress_callback,
            )

            if self.bucket.object_exists(oss_key):
                logger.info(f"\n[OSS] Upload success: {oss_key}")
                return True

            logger.error(f"[OSS] Upload verification failed: {oss_key}")
            return False

        except Exception as e:
            logger.error(f"[OSS] Upload failed: {e}")
            raise

    def list_objects(self, prefix: str = "") -> list[str]:
        """
        List objects under a given prefix
        """

        keys = []

        try:
            for obj in oss2.ObjectIterator(self.bucket, prefix=prefix):
                keys.append(obj.key)

            logger.info(f"[OSS] Listed {len(keys)} objects under {prefix}")

            return keys

        except Exception as e:
            logger.error(f"[OSS] List objects failed: {e}")
            return []

    def get_file_size_gb(self, oss_key: str) -> float:
        """
        Get object size in GB
        """

        try:
            info = self.bucket.head_object(oss_key)
            size_gb = info.content_length / 1024 / 1024 / 1024

            return round(size_gb, 2)

        except Exception as e:
            logger.error(f"[OSS] Failed to get size: {oss_key}, error={e}")
            return 0.0

    def generate_external_table_location(self, table_name: str) -> str:
        """
        Generate OSS path for external table
        """

        return f"oss://{AliyunConfig.OSS_BUCKET}/{AliyunConfig.OSS_RAW_PREFIX}{table_name}/"