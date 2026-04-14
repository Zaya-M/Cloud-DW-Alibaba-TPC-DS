-- ============================================================
-- DWD Layer: Internal Partitioned Table (Cleaned Data, Monthly Partition, ORC Format)
-- Description: Inserted from ODS external tables after data cleansing and enrichment
--              Partitioned by ds (monthly) for efficient query and management
-- ============================================================
-- File: sql/dwd/create_dwd_tables.sql

-- DWD: Store Sales Detail Wide Table (cleaned and enriched fact table)
-- Source: joined from ods_store_sales_ext + ods_date_dim_ext + ods_item_ext
CREATE TABLE IF NOT EXISTS dwd_store_sales
(
    sale_date           STRING      COMMENT 'Sales date (YYYY-MM-DD)',
    sale_year           INT         COMMENT 'Sales year',
    sale_month          INT         COMMENT 'Sales month',
    sale_quarter        INT         COMMENT 'Sales quarter (1-4)',
    is_weekend          STRING      COMMENT 'Weekend flag (Y/N)',
    item_sk             BIGINT      COMMENT 'Item surrogate key',
    item_id             STRING      COMMENT 'Item ID',
    item_category       STRING      COMMENT 'Item category',
    item_class          STRING      COMMENT 'Item class',
    item_brand          STRING      COMMENT 'Brand',
    item_current_price  DECIMAL(7,2) COMMENT 'Current item price',
    customer_sk         BIGINT      COMMENT 'Customer surrogate key',
    store_sk            BIGINT      COMMENT 'Store surrogate key',
    ticket_number       BIGINT      COMMENT 'Ticket number',
    quantity            INT         COMMENT 'Quantity sold',
    sales_price         DECIMAL(7,2) COMMENT 'Actual sales price',
    ext_sales_price     DECIMAL(7,2) COMMENT 'Extended sales amount',
    wholesale_cost      DECIMAL(7,2) COMMENT 'Wholesale cost',
    net_profit          DECIMAL(7,2) COMMENT 'Net profit',
    coupon_amt          DECIMAL(7,2) COMMENT 'Coupon amount',
    -- Data quality flag
    is_valid            STRING      COMMENT 'Y=valid record, N=filtered record'
)
PARTITIONED BY (ds STRING COMMENT 'Partition date (YYYYMM), monthly partition')
STORED AS ORC
TBLPROPERTIES('orc.compress'='SNAPPY')
COMMENT 'DWD Layer - Store sales detail table (cleaned, ORC format, monthly partitioned)';