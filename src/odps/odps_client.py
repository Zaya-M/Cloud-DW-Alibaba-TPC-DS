# ============================================================
# File: src/odps/odps_client.py
# ============================================================

import odps
from odps import ODPS
from typing import Optional, Dict

from src.utils.config import AliyunConfig
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ODPSClient:
    """
    MaxCompute client wrapper (Singleton pattern)
    """

    _instance: Optional[ODPS] = None

    @classmethod
    def get_instance(cls) -> ODPS:
        """
        Get ODPS instance (singleton)
        """

        if cls._instance is None:
            try:
                AliyunConfig.validate()

                cls._instance = ODPS(
                    access_id=AliyunConfig.ACCESS_KEY_ID,
                    secret_access_key=AliyunConfig.ACCESS_KEY_SECRET,
                    project=AliyunConfig.ODPS_PROJECT,
                    endpoint=AliyunConfig.ODPS_ENDPOINT,
                )

                # Connection validation (lightweight check)
                cls._instance.exist_table("___connection_test_table___")

                logger.info(
                    f"[ODPS] Connected successfully. "
                    f"Project={AliyunConfig.ODPS_PROJECT}, "
                    f"Endpoint={AliyunConfig.ODPS_ENDPOINT}"
                )

            except Exception as e:
                logger.error(f"[ODPS] Connection failed: {str(e)}")
                raise

        return cls._instance

    @classmethod
    def run_sql(cls, sql: str, hints: Dict = None) -> odps.models.Instance:
        """
        Execute ODPS SQL asynchronously
        """

        o = cls.get_instance()

        try:
            instance = o.run_sql(sql, hints=hints)

            logger.info(
                f"[ODPS] SQL submitted: {sql[:100].replace(chr(10), ' ')}..."
            )

            return instance

        except Exception as e:
            logger.error(f"[ODPS] SQL execution failed: {str(e)}")
            raise

    @classmethod
    def get_table_row_count(cls, table_name: str, partition: str = None) -> int:
        """
        Get table row count (for data volume metrics)
        """

        o = cls.get_instance()

        if partition:
            sql = f"SELECT COUNT(*) as cnt FROM {table_name} WHERE {partition}"
        else:
            sql = f"SELECT COUNT(*) as cnt FROM {table_name}"

        try:
            with o.execute_sql(sql).open_reader() as reader:
                for record in reader:
                    count = int(record["cnt"])
                    logger.info(
                        f"[ODPS] Row count for {table_name} ({partition}): {count}"
                    )
                    return count

        except Exception as e:
            logger.error(f"[ODPS] Failed to get row count: {str(e)}")
            raise

    @classmethod
    def get_table_info(cls, table_name: str) -> dict:
        """
        Get basic table metadata
        """

        o = cls.get_instance()

        try:
            table = o.get_table(table_name)

            # Column metadata
            columns = [
                {"name": col.name, "type": str(col.type)}
                for col in table.schema.columns
            ]

            # Partition metadata
            partitions = []
            if table.schema.partitions:
                partitions = [p.name for p in table.schema.partitions]

            # Note: num_rows may be inaccurate (requires ANALYZE)
            row_count = table.num_rows

            # Note: size may be None depending on metadata availability
            size_gb = None
            if table.size:
                size_gb = round(table.size / (1024 ** 3), 2)

            info = {
                "name": table_name,
                "row_count": row_count,
                "size_gb": size_gb,
                "partitions": partitions,
                "columns": columns,
            }

            logger.info(f"[ODPS] Table info fetched: {table_name}")

            return info

        except Exception as e:
            logger.error(f"[ODPS] Failed to get table info: {str(e)}")
            raise