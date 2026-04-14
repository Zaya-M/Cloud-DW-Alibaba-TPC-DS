# ============================================================
# 文件：src/odps/sql_runner.py
# ============================================================

import re
import time
from pathlib import Path

from src.odps.odps_client import ODPSClient
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ODPSSQLRunner:
    """
    ODPS SQL 执行器
    """

    def __init__(self, ds: str):
        self.ds = ds
        self.o = ODPSClient.get_instance()

    def _replace_params(self, sql: str) -> str:
        """
        替换 SQL 中的调度参数
        支持：
            ${ds}
            $[ds]
        """

        sql = sql.replace("${ds}", self.ds)
        sql = sql.replace("$[ds]", self.ds)

        return sql

    def _split_sql(self, sql: str) -> list:
        """
        拆分SQL（处理多语句）
        简单但实用版本：
        - 按分号分割
        - 去除注释和空语句
        """

        # 去掉 -- 注释
        sql = re.sub(r"--.*", "", sql)

        # 去掉 /* */ 注释
        sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.S)

        # 按分号切分
        parts = sql.split(";")

        # 清洗
        sql_list = [p.strip() for p in parts if p.strip()]

        return sql_list

    def run_sql_file(self, sql_file_path: str) -> bool:
        """
        执行 SQL 文件
        """

        logger.info(f"[SQLRunner] Start file: {sql_file_path}, ds={self.ds}")

        try:
            # ✅ 读取文件
            path = Path(sql_file_path)
            if not path.exists():
                raise FileNotFoundError(f"SQL文件不存在: {sql_file_path}")

            raw_sql = path.read_text(encoding="utf-8")

            # ✅ 参数替换
            sql_content = self._replace_params(raw_sql)

            # ✅ 拆分SQL
            sql_list = self._split_sql(sql_content)

            logger.info(f"[SQLRunner] Total SQL count: {len(sql_list)}")

            # ✅ 逐条执行
            for idx, sql in enumerate(sql_list, 1):
                short_sql = sql[:80].replace("\n", " ")

                logger.info(f"[SQLRunner] Running ({idx}/{len(sql_list)}): {short_sql}...")

                start_time = time.time()

                instance = ODPSClient.run_sql(sql)

                # 🔥 核心：等待执行完成
                instance.wait_for_success()

                duration = round(time.time() - start_time, 2)

                logger.info(
                    f"[SQLRunner] Success ({idx}/{len(sql_list)}) "
                    f"in {duration}s"
                )

            logger.info(f"[SQLRunner] File SUCCESS: {sql_file_path}")
            return True

        except Exception as e:
            logger.error(f"[SQLRunner] File FAILED: {sql_file_path}, error={e}")
            raise

    def run_with_retry(self, sql_file_path: str, max_retries: int = 2) -> bool:
        """
        带重试执行
        """

        for attempt in range(max_retries + 1):
            try:
                return self.run_sql_file(sql_file_path)

            except Exception as e:
                if attempt < max_retries:
                    wait_sec = 30 * (attempt + 1)
                    logger.warning(
                        f"[SQLRunner] Retry {attempt+1}/{max_retries}, "
                        f"wait {wait_sec}s, error={e}"
                    )
                    time.sleep(wait_sec)
                else:
                    logger.error(
                        f"[SQLRunner] FAILED after {max_retries} retries: {e}"
                    )
                    return False