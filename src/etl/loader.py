# ============================================================
# File: src/etl/loader.py
# ============================================================

import os

from src.odps.odps_client import ODPSClient
from src.oss.oss_client import OSSClient
from src.utils.logger import get_logger

logger = get_logger(__name__)


class DataLoader:
    """
    Data loading controller (ETL layer orchestrator)
    """

    TABLE_MAPPING = {
        "store_sales": "ods_store_sales_ext",
        "customer": "ods_customer_ext",
        "date_dim": "ods_date_dim_ext",
        "item": "ods_item_ext",
    }

    def __init__(self):
        self.odps = ODPSClient.get_instance()
        self.oss = OSSClient()

    def verify_oss_data(self) -> dict:
        """
        Validate data files in OSS (Object Storage Service)
        """

        logger.info("[Loader] Verifying OSS data files...")
        results = {}

        for table_name in self.TABLE_MAPPING.keys():
            oss_key = f"raw/tpcds/{table_name}/{table_name}.dat"

            try:
                # Check whether file exists in OSS
                exists = self.oss.bucket.object_exists(oss_key)

                size_gb = 0.0

                if exists:
                    size_gb = self.oss.get_file_size_gb(oss_key)

                    logger.info(
                        f"✓ {table_name}: exists ({size_gb:.2f} GB)"
                    )
                else:
                    logger.warning(f"✗ {table_name}: file not found")

                results[table_name] = {
                    "exists": exists,
                    "size_gb": round(size_gb, 2),
                }

            except Exception as e:
                logger.error(f"[Loader] Verification failed: {table_name}, error={e}")
                results[table_name] = {
                    "exists": False,
                    "size_gb": 0.0,
                }

        return results

    def get_table_row_counts(self) -> dict:
        """
        Get row counts of all mapped tables (expensive operation)
        """

        logger.info("[Loader] Counting rows in tables (this may consume compute resources)...")
        counts = {}

        for table_name, odps_table in self.TABLE_MAPPING.items():
            try:
                count = ODPSClient.get_table_row_count(odps_table)
                counts[table_name] = count

                logger.info(f"  {odps_table}: {count:,} rows")

            except Exception as e:
                logger.error(f"[Loader] Failed to count rows: {odps_table}, error={e}")
                counts[table_name] = 0

        total = sum(counts.values())

        logger.info(
            f"\n[Loader] Total rows across all tables: {total:,} ({total/1e8:.2f} hundred million)"
        )

        return counts