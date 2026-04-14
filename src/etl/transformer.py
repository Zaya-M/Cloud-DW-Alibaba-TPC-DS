# ============================================================
# File: src/etl/transformer.py
# ============================================================

import os
from datetime import datetime, timedelta

from src.odps.sql_runner import ODPSSQLRunner
from src.etl.quality import CloudQualityChecker
from src.utils.logger import get_logger

logger = get_logger(__name__)

SQL_DIR = os.path.join(os.path.dirname(__file__), "../../sql/etl")


class ETLTransformer:
    """
    ETL Pipeline Controller
    Orchestrates ODS → DWD → DWS → ADS data flow
    """

    def __init__(self, ds: str):
        self.ds = ds
        self.runner = ODPSSQLRunner(ds)
        self.quality = CloudQualityChecker(ds)

    def run_ods_to_dwd(self) -> bool:
        logger.info(f"[Step 1] Start ODS → DWD, ds={self.ds}")

        try:
            sql_file = os.path.join(SQL_DIR, "ods_to_dwd.sql")

            success = self.runner.run_with_retry(sql_file)
            if not success:
                return False

            # Data quality validation for core fact table
            self.quality.check_dwd_store_sales()

            return True

        except Exception as e:
            logger.error(f"[Step 1] Failed: {e}")
            return False

    def run_dwd_to_dws(self) -> bool:
        logger.info(f"[Step 2] Start DWD → DWS, ds={self.ds}")

        try:
            sql_file = os.path.join(SQL_DIR, "dwd_to_dws.sql")

            success = self.runner.run_with_retry(sql_file)
            if not success:
                return False

            # Optional extended data quality checks
            # self.quality.check_dws_metrics()

            return True

        except Exception as e:
            logger.error(f"[Step 2] Failed: {e}")
            return False

    def run_dws_to_ads(self) -> bool:
        logger.info(f"[Step 3] Start DWS → ADS, ds={self.ds}")

        try:
            sql_file = os.path.join(SQL_DIR, "dws_to_ads.sql")

            success = self.runner.run_with_retry(sql_file)
            if not success:
                return False

            return True

        except Exception as e:
            logger.error(f"[Step 3] Failed: {e}")
            return False

    def run_full_pipeline(self) -> bool:
        start_time = datetime.now()

        logger.info("=" * 50)
        logger.info(f"Start full ETL pipeline, ds={self.ds}")
        logger.info("=" * 50)

        steps = [
            ("ODS→DWD", self.run_ods_to_dwd),
            ("DWD→DWS", self.run_dwd_to_dws),
            ("DWS→ADS", self.run_dws_to_ads),
        ]

        for step_name, step_func in steps:
            logger.info(f"\nExecuting step: {step_name}")

            success = step_func()

            if not success:
                logger.error(f"❌ Step failed: {step_name}, pipeline stopped")
                return False

            logger.info(f"✅ Step completed: {step_name}")

        elapsed = (datetime.now() - start_time).total_seconds() / 60

        logger.info("=" * 50)
        logger.info(f"✅ ETL pipeline finished successfully, total time: {elapsed:.1f} minutes")
        logger.info("=" * 50)

        return True

    @staticmethod
    def get_all_months(start: str = "200101", end: str = "200312") -> list[str]:
        """
        Generate monthly partition list for ETL scheduling
        """

        months = []

        current = datetime.strptime(start, "%Y%m")
        end_dt = datetime.strptime(end, "%Y%m")

        while current <= end_dt:
            months.append(current.strftime("%Y%m"))

            # Move to next month (safe month increment)
            current = (current.replace(day=1) + timedelta(days=32)).replace(day=1)

        return months