-- ============================================================
-- File: sql/ods/create_ods_tables.sql
-- Project: MaxCompute (ODPS) ODS Table Definitions
-- NOTE:
--   MaxCompute SQL differs from MySQL:
--   1. No AUTO_INCREMENT (use STRING/BIGINT keys instead)
--   2. Partition syntax: PARTITIONED BY (ds STRING)
--   3. External tables read directly from OSS (no ingestion needed)
--   4. ORC is recommended for performance (columnar format)
-- Execution: DataWorks Data Studio or PyODPS
-- ============================================================

-- ============================================================
-- ODS Layer: External Tables (read data directly from OSS)
-- Benefits:
--   - No storage cost in MaxCompute
--   - Suitable for development/testing
-- Note:
--   In production, internal tables + ETL pipelines are preferred
-- ============================================================

-- ============================================================
-- Fact Table: Store Sales (core table, ~280M rows)
-- Source: oss://your-bucket/raw/tpcds/store_sales/store_sales.dat
-- ============================================================
CREATE EXTERNAL TABLE IF NOT EXISTS ods_store_sales_ext (
    ss_sold_date_sk         BIGINT      COMMENT 'Sale date surrogate key (date_dim)',
    ss_sold_time_sk         BIGINT      COMMENT 'Sale time surrogate key',
    ss_item_sk              BIGINT      COMMENT 'Item key (item)',
    ss_customer_sk          BIGINT      COMMENT 'Customer key (customer)',
    ss_cdemo_sk             BIGINT      COMMENT 'Customer demographic key',
    ss_hdemo_sk             BIGINT      COMMENT 'Household demographic key',
    ss_addr_sk              BIGINT      COMMENT 'Address key',
    ss_store_sk             BIGINT      COMMENT 'Store key (store)',
    ss_promo_sk             BIGINT      COMMENT 'Promotion key',
    ss_ticket_number        BIGINT      COMMENT 'Ticket number',
    ss_quantity             INT         COMMENT 'Quantity sold',
    ss_wholesale_cost       DECIMAL(7,2) COMMENT 'Wholesale cost',
    ss_list_price           DECIMAL(7,2) COMMENT 'List price',
    ss_sales_price          DECIMAL(7,2) COMMENT 'Sales price',
    ss_ext_discount_amt     DECIMAL(7,2) COMMENT 'Extended discount amount',
    ss_ext_sales_price      DECIMAL(7,2) COMMENT 'Extended sales price (qty × price)',
    ss_ext_wholesale_cost   DECIMAL(7,2) COMMENT 'Extended wholesale cost',
    ss_ext_list_price       DECIMAL(7,2) COMMENT 'Extended list price',
    ss_ext_tax              DECIMAL(7,2) COMMENT 'Tax amount',
    ss_coupon_amt           DECIMAL(7,2) COMMENT 'Coupon amount',
    ss_net_paid             DECIMAL(7,2) COMMENT 'Net paid amount',
    ss_net_paid_inc_tax     DECIMAL(7,2) COMMENT 'Net paid including tax',
    ss_net_profit           DECIMAL(7,2) COMMENT 'Net profit'
)
STORED BY 'com.aliyun.odps.CsvStorageHandler'
WITH SERDEPROPERTIES (
    'odps.text.option.delimiter' = '|',
    'odps.text.option.null.indicator' = ''
)
LOCATION 'oss://your-bucket-name/raw/tpcds/store_sales/'
COMMENT 'ODS layer - TPC-DS store sales fact table (~280M rows)';


-- ============================================================
-- Dimension Table: Customer
-- ============================================================
CREATE EXTERNAL TABLE IF NOT EXISTS ods_customer_ext (
    c_customer_sk           BIGINT,
    c_customer_id           STRING      COMMENT 'Customer unique ID',
    c_current_cdemo_sk      BIGINT,
    c_current_hdemo_sk      BIGINT,
    c_current_addr_sk       BIGINT,
    c_first_shipto_date_sk  BIGINT,
    c_first_sales_date_sk   BIGINT,
    c_salutation            STRING,
    c_first_name            STRING,
    c_last_name             STRING,
    c_preferred_cust_flag   STRING,
    c_birth_day             INT,
    c_birth_month           INT,
    c_birth_year            INT,
    c_birth_country         STRING,
    c_login                 STRING,
    c_email_address         STRING,
    c_last_review_date_sk   BIGINT
)
STORED BY 'com.aliyun.odps.CsvStorageHandler'
WITH SERDEPROPERTIES ('odps.text.option.delimiter' = '|')
LOCATION 'oss://your-bucket-name/raw/tpcds/customer/'
COMMENT 'ODS layer - TPC-DS customer dimension table';


-- ============================================================
-- Dimension Table: Date
-- ============================================================
CREATE EXTERNAL TABLE IF NOT EXISTS ods_date_dim_ext (
    d_date_sk               BIGINT      COMMENT 'Date surrogate key',
    d_date_id               STRING,
    d_date                  STRING      COMMENT 'Date (YYYY-MM-DD)',
    d_month_seq             INT,
    d_week_seq              INT,
    d_quarter_seq           INT,
    d_year                  INT         COMMENT 'Year',
    d_dow                   INT         COMMENT 'Day of week (0-6)',
    d_moy                   INT         COMMENT 'Month (1-12)',
    d_dom                   INT         COMMENT 'Day of month',
    d_qoy                   INT         COMMENT 'Quarter month',
    d_fy_year               INT,
    d_fy_quarter_seq        INT,
    d_fy_week_seq           INT,
    d_day_name              STRING      COMMENT 'Day name',
    d_quarter_name          STRING,
    d_holiday               STRING,
    d_weekend               STRING      COMMENT 'Y/N weekend flag',
    d_following_holiday     STRING,
    d_first_dom             INT,
    d_last_dom              INT,
    d_same_day_ly           INT,
    d_same_day_lq           INT,
    d_current_day           STRING,
    d_current_week          STRING,
    d_current_month         STRING,
    d_current_quarter       STRING,
    d_current_year          STRING
)
STORED BY 'com.aliyun.odps.CsvStorageHandler'
WITH SERDEPROPERTIES ('odps.text.option.delimiter' = '|')
LOCATION 'oss://your-bucket-name/raw/tpcds/date_dim/'
COMMENT 'ODS layer - TPC-DS date dimension table';


-- ============================================================
-- Dimension Table: Item
-- ============================================================
CREATE EXTERNAL TABLE IF NOT EXISTS ods_item_ext (
    i_item_sk               BIGINT,
    i_item_id               STRING,
    i_rec_start_date        STRING,
    i_rec_end_date          STRING,
    i_item_desc             STRING,
    i_current_price         DECIMAL(7,2),
    i_wholesale_cost        DECIMAL(7,2),
    i_brand_id              INT,
    i_brand                 STRING      COMMENT 'Brand name',
    i_class_id              INT,
    i_class                 STRING      COMMENT 'Item class',
    i_category_id           INT,
    i_category              STRING      COMMENT 'Item category',
    i_manufact_id           INT,
    i_manufact              STRING,
    i_size                  STRING,
    i_formulation           STRING,
    i_color                 STRING,
    i_units                 STRING,
    i_container             STRING,
    i_manager_id            INT,
    i_product_name          STRING
)
STORED BY 'com.aliyun.odps.CsvStorageHandler'
WITH SERDEPROPERTIES ('odps.text.option.delimiter' = '|')
LOCATION 'oss://your-bucket-name/raw/tpcds/item/'
COMMENT 'ODS layer - TPC-DS item dimension table';