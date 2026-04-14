# ============================================================
# File: main.py
# Description: Entry point of the project, controls pipeline execution via CLI
# Environment: WSL Python 3.10+
# Usage examples:
#   python main.py --step upload          # Upload data to OSS
#   python main.py --step init_tables     # Create tables in MaxCompute
#   python main.py --step etl --ds 200101 # Run ETL for a single month
#   python main.py --step etl_all         # Run full ETL pipeline (all months)
#   python main.py --step verify          # Verify data integrity and row counts
# ============================================================

import argparse
import sys
from src.utils.logger import get_logger
from src.utils.config import AliyunConfig

logger = get_logger("main")


def step_upload_data():
    """Step 1: Upload TPC-DS dataset to OSS"""
    from data_gen.upload_to_oss import OSSUploader
    uploader = OSSUploader()
    uploader.upload_all_priority_tables()


def step_init_tables():
    """Step 2: Create all data warehouse tables in MaxCompute"""
    from src.odps.odps_client import ODPSClient
    from src.odps.sql_runner import ODPSSQLRunner

    runner = ODPSSQLRunner(ds="000000")

    sql_files = [
        "sql/ods/create_ods_tables.sql",
        "sql/dwd/create_dwd_tables.sql",
        "sql/dws/create_dws_tables.sql",
        "sql/ads/create_ads_tables.sql",
    ]

    for f in sql_files:
        runner.run_sql_file(f)
        logger.info(f"Executed successfully: {f}")


def step_etl_single(ds: str):
    """Step 3: Run ETL pipeline for a single month"""
    from src.etl.transformer import ETLTransformer

    transformer = ETLTransformer(ds)
    transformer.run_full_pipeline()


def step_etl_all():
    """Step 4: Run full ETL pipeline for all months"""
    from src.etl.transformer import ETLTransformer

    months = ETLTransformer.get_all_months("200101", "200312")

    logger.info(f"Starting full ETL pipeline for {len(months)} months")

    for i, ds in enumerate(months, 1):
        logger.info(f"Processing {i}/{len(months)}: {ds}")
        try:
            step_etl_single(ds)
        except Exception as e:
            logger.error(f"Failed for {ds}: {e}")
            continue

    logger.info("Full ETL pipeline completed")


def step_verify():
    """Step 5: Validate data and generate statistics report"""
    from src.etl.loader import DataLoader

    loader = DataLoader()

    logger.info("=== OSS Data Verification ===")
    loader.verify_oss_data()

    logger.info("=== MaxCompute Table Row Counts ===")
    counts = loader.get_table_row_counts()

    total_rows = sum(counts.values())

    logger.info("=" * 50)
    logger.info("Data Summary Report:")
    for table, count in sorted(counts.items(), key=lambda x: x[1], reverse=True):
        logger.info(f"{table}: {count/1e8:.2f} hundred-million rows ({count:,})")
    logger.info(f"TOTAL: {total_rows/1e8:.2f} hundred-million rows")
    logger.info("=" * 50)


def main():
    parser = argparse.ArgumentParser(description="TPC-DS Cloud Data Warehouse ETL Pipeline")

    parser.add_argument(
        "--step",
        choices=["upload", "init_tables", "etl", "etl_all", "verify"],
        required=True,
        help="Pipeline step to execute"
    )

    parser.add_argument(
        "--ds",
        default=None,
        help="Dataset month in format YYYYMM (required for ETL step)"
    )

    args = parser.parse_args()

    try:
        AliyunConfig.validate()
    except ValueError as e:
        logger.error(f"Configuration validation failed: {e}")
        sys.exit(1)

    if args.step == "upload":
        step_upload_data()
    elif args.step == "init_tables":
        step_init_tables()
    elif args.step == "etl":
        if not args.ds:
            logger.error("--ds is required for ETL step (e.g. --ds 200101)")
            sys.exit(1)
        step_etl_single(args.ds)
    elif args.step == "etl_all":
        step_etl_all()
    elif args.step == "verify":
        step_verify()


if __name__ == "__main__":
    main()