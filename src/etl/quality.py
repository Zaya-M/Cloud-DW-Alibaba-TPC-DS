# ============================================================
# File: src/etl/quality.py
# ============================================================

from src.odps.odps_client import ODPSClient
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CloudQualityChecker:
    """
    Data Quality Checker for cloud data warehouse pipeline.
    """

    def __init__(self, ds: str):
        self.ds = ds
        self.o = ODPSClient.get_instance()

    def _run_check_sql(self, check_name: str, sql: str, threshold: float = 0.05) -> bool:
        """
        Execute a quality check SQL and evaluate result against threshold.
        Returns:
            bool: whether the check passes
        """

        try:
            logger.info(f"  [QC] Running check: {check_name}")

            instance = ODPSClient.run_sql(sql)
            instance.wait_for_success()

            with instance.open_reader() as reader:
                for record in reader:
                    rate = list(record.values())[0]
                    rate = float(rate if rate is not None else 0)

                    logger.info(f"  [QC] {check_name} = {rate:.4f} (threshold {threshold})")

                    if rate > threshold:
                        logger.warning(
                            f"  [QC] ❌ {check_name} failed: {rate:.4f} > {threshold}"
                        )
                        return False

                    return True

            logger.warning(f"  [QC] {check_name} returned no result, marked as failed")
            return False

        except Exception as e:
            logger.error(f"  [QC] Check failed: {check_name}, error={e}")
            return False

    def check_dwd_store_sales(self) -> bool:
        """
        Data quality checks for DWD layer (store_sales).
        """

        logger.info(f"[QC] Starting DWD quality checks, ds={self.ds}")

        results = []

        # 1. Invalid data ratio
        sql_invalid_rate = f"""
        SELECT
            SUM(CASE WHEN is_valid = 'N' THEN 1 ELSE 0 END) / COUNT(*) AS invalid_rate
        FROM dwd_store_sales
        WHERE ds = '{self.ds}'
        """

        results.append(
            self._run_check_sql("Invalid data ratio", sql_invalid_rate, threshold=0.10)
        )

        # 2. Unknown category ratio
        sql_category_null = f"""
        SELECT
            SUM(CASE WHEN item_category = 'Unknown' THEN 1 ELSE 0 END) / COUNT(*) AS unknown_rate
        FROM dwd_store_sales
        WHERE ds = '{self.ds}'
        """

        results.append(
            self._run_check_sql("Unknown category ratio", sql_category_null, threshold=0.20)
        )

        # 3. Extreme negative profit ratio
        sql_negative_profit = f"""
        SELECT
            SUM(CASE WHEN net_profit < -100 THEN 1 ELSE 0 END) / COUNT(*) AS neg_profit_rate
        FROM dwd_store_sales
        WHERE ds = '{self.ds}'
        """

        results.append(
            self._run_check_sql("Extreme negative profit ratio", sql_negative_profit, threshold=0.05)
        )

        passed = sum(results)
        total = len(results)

        if all(results):
            logger.info(f"[QC] ✅ All DWD checks passed: {passed}/{total}")
        else:
            logger.warning(f"[QC] ⚠️ DWD quality check: {passed}/{total} passed")

        return all(results)

    def check_row_count_vs_ods(self) -> bool:
        """
        Compare row counts between ODS and DWD layers.
        """

        logger.info(f"[QC] Row count consistency check, ds={self.ds}")

        try:
            # ODS count
            ods_sql = f"""
            SELECT COUNT(*) AS cnt
            FROM ods_store_sales_ext
            WHERE ds = '{self.ds}'
            """

            ods_instance = ODPSClient.run_sql(ods_sql)
            ods_instance.wait_for_success()

            with ods_instance.open_reader() as reader:
                ods_count = list(reader)[0][0]

            # DWD count
            dwd_sql = f"""
            SELECT COUNT(*) AS cnt
            FROM dwd_store_sales
            WHERE ds = '{self.ds}'
            """

            dwd_instance = ODPSClient.run_sql(dwd_sql)
            dwd_instance.wait_for_success()

            with dwd_instance.open_reader() as reader:
                dwd_count = list(reader)[0][0]

            ods_count = int(ods_count)
            dwd_count = int(dwd_count)

            ratio = dwd_count / ods_count if ods_count > 0 else 0

            logger.info(f"[QC] ODS={ods_count:,}, DWD={dwd_count:,}, ratio={ratio:.4f}")

            # acceptable range
            if 0.90 <= ratio <= 1.05:
                logger.info("[QC] ✅ Row count check passed")
                return True
            else:
                logger.warning("[QC] ❌ Row count mismatch detected")
                return False

        except Exception as e:
            logger.error(f"[QC] Row count check failed: {e}")
            return False