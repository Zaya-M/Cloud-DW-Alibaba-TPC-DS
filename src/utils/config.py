# ============================================================
# 文件：src/utils/config.py
# 作用：统一读取阿里云配置，所有模块都从这里获取配置
# 环境：需要 python-dotenv
# ============================================================

import os
from dotenv import load_dotenv

load_dotenv()


class AliyunConfig:
    """
    阿里云配置读取器（单例模式）
    所有阿里云凭证和配置从 .env 文件读取
    """

    # OSS 配置
    ACCESS_KEY_ID     = os.getenv("ALIYUN_ACCESS_KEY_ID")
    ACCESS_KEY_SECRET = os.getenv("ALIYUN_ACCESS_KEY_SECRET")
    OSS_BUCKET        = os.getenv("OSS_BUCKET_NAME")
    OSS_ENDPOINT      = os.getenv("OSS_ENDPOINT")
    OSS_RAW_PREFIX    = os.getenv("OSS_RAW_DATA_PREFIX", "raw/tpcds/")

    # MaxCompute 配置
    ODPS_PROJECT      = os.getenv("ODPS_PROJECT_NAME")
    ODPS_ENDPOINT     = os.getenv("ODPS_ENDPOINT")

    # 数据配置
    SCALE_FACTOR      = int(os.getenv("TPCDS_SCALE_FACTOR", "10"))
    LOCAL_DATA_PATH   = os.getenv("LOCAL_DATA_PATH", "/tmp/tpcds_data")

    @classmethod
    def validate(cls):
        """
        验证必要配置是否都已填写
        在程序启动时调用，防止因漏填配置导致奇怪的报错
        """
        required = {
            "ALIYUN_ACCESS_KEY_ID":     cls.ACCESS_KEY_ID,
            "ALIYUN_ACCESS_KEY_SECRET": cls.ACCESS_KEY_SECRET,
            "OSS_BUCKET_NAME":          cls.OSS_BUCKET,
            "OSS_ENDPOINT":             cls.OSS_ENDPOINT,
            "ODPS_PROJECT_NAME":        cls.ODPS_PROJECT,
            "ODPS_ENDPOINT":            cls.ODPS_ENDPOINT,
        }
        missing = [k for k, v in required.items() if not v]
        if missing:
            raise ValueError(f"以下环境变量未配置：{missing}\n请检查 .env 文件")
        return True

