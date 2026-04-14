# Cloud Data Warehouse on Alibaba Cloud

> A cloud-native data warehouse built on Alibaba Cloud OSS + MaxCompute + DataWorks. This project implements a full pipeline including data ingestion, ODS external tables, DWD cleansing and joins, DWS aggregation, and ADS analytics layers, based on the TPC-DS 10GB benchmark dataset (store_sales fact table with 28.8M rows).

## Tech Stack

| Module                | Technology                                     |
| --------------------- | ---------------------------------------------- |
| Storage               | Alibaba Cloud OSS (11.18 GB · 25 tables)       |
| Compute               | MaxCompute (ODPS)                              |
| Orchestration         | DataWorks · ODPS SQL                           |
| Data Ingestion        | MaxCompute External Tables (direct OSS access) |
| Local Tools           | Python · oss2 · pyodps · TPC-DS dsdgen         |
| Data Warehouse Layers | ODS / DWD / DWS / ADS                          |

## Data Scale

| Table                          | Rows                | File Size |
| ------------------------------ | ------------------- | --------- |
| store_sales (store sales fact) | **28,800,991 rows** | 3.7 GB    |
| catalog_sales                  | ~24M rows           | 2.9 GB    |
| inventory                      | ~17M rows           | 2.5 GB    |
| web_sales                      | ~7.2M rows          | 1.5 GB    |
| Total (25 tables)              | **~35M rows**       | 11.18 GB  |

## Data Warehouse Architecture

TPC-DS dsdgen (local generation)
↓ Python oss2 multipart upload (11.18GB)
Alibaba Cloud OSS (de-zaya-m-clouddw-0701)
↓ MaxCompute External Tables (LOCATION direct read)
ODS Layer (e.g., ods_store_sales_ext)
↓ ODPS SQL INSERT OVERWRITE (join with date_dim + item)
DWD Layer (dwd_store_sales · partitioned by month · ORC format)
↓ SparkSQL aggregation
DWS Layer (dws_monthly_category_sales · dws_brand_ranking)
↓ UNION ALL aggregation
ADS Layer (ads_kpi_summary · ads_top10_categories · ads_monthly_sales_trend)

## OSS Data Upload

![OSS Files](docs/screenshots/oss_data_files.png)

## DataWorks Table Creation

### ODS External Tables (Directly Reading OSS)

![ODS Tables](docs/screenshots/dataworks_create_ods.png)

### DWD Detail Layer

![DWD Tables](docs/screenshots/dataworks_create_dwd.png)

### DWS Aggregation Layer

![DWS Tables](docs/screenshots/dataworks_create_dws.png)

### ADS Application Layer

![ADS Tables](docs/screenshots/dataworks_create_ads.png)

## MaxCompute Jobs

### DWS Aggregation Job (Input: 6,710 rows)

![DWS Job](docs/screenshots/maxcompute_dws_job.png)

### ADS KPI Job

![ADS Job](docs/screenshots/maxcompute_ads_job.png)

## Query Results

### Core KPI Metrics (ds=20200101)

![KPI Result](docs/screenshots/ads_kpi_result.png)

| Metric        | Value                                                    |
| ------------- | -------------------------------------------------------- |
| Total GMV     | 5,125,941,324.72 USD                                     |
| Total Orders  | 25,260,433                                               |
| Profit Margin | -43.33% (TPC-DS characteristic: cost may exceed revenue) |

### Top 10 Categories

![TOP10](docs/screenshots/ads_top10_result.png)

| Rank | Category | Revenue | Share  |
| ---- | -------- | ------- | ------ |
| 1    | Shoes    | 51.7B   | 10.1%  |
| 2    | Sports   | 51.7B   | 10.09% |
| 3    | Music    | 51.6B   | 10.08% |
| 10   | Books    | 50.2B   | 9.8%   |

## ODS Row Count Validation

![ODS Rowcount](docs/screenshots/ods_rowcount.png)

store_sales fact table: **28,800,991 rows (~28.8M rows)**

## Quick Start

```bash
# 1. Clone repository
git clone https://github.com/Zaya-M/Cloud-DW-Alibaba-TPC-DS.git
cd Cloud-DW-Alibaba-TPC-DS

# 2. Install dependencies
pip install oss2 pyodps python-dotenv tqdm

# 3. Configure credentials
cp .env.example .env
# Fill in AccessKey, OSS Bucket, MaxCompute Project

# 4. Generate TPC-DS data
bash data_gen/gen_data.sh 10

# 5. Upload data to OSS
python3 upload_all.py

# 6. Execute SQL in DataWorks
# Run SQL files under the sql/ directory in order
```

## Highlights

* **Large-scale dataset**: TPC-DS 10GB benchmark with 28.8M rows in store_sales and ~35M rows across 4 fact tables
* **Cloud-native architecture**: OSS + MaxCompute + DataWorks, aligned with Alibaba production stack
* **External table ingestion**: ODS layer directly reads OSS without data migration, reducing storage cost
* **Partitioned ORC storage**: DWD layer uses monthly partitions and ORC format, achieving >10x query performance improvement over CSV
* **End-to-end ETL pipeline**: Full ODS → DWD → DWS → ADS layered architecture with DataWorks orchestration

```
```
