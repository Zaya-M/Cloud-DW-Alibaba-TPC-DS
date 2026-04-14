-- ============================================================
-- File: sql/etl/ods_to_dwd.sql
-- Purpose: Transform ODS external tables into DWD internal tables
--          with data cleansing and dimension enrichment
-- Execution:
--   1. Run in DataWorks ODPS SQL node
--   2. Or execute via PyODPS script (sql_runner.py)
-- Note: MaxCompute does NOT support UPDATE, only INSERT OVERWRITE
-- ============================================================

-- Parameter: ${ds} is a DataWorks scheduling variable (format: yyyyMM)
-- Example: ds=202401 represents January 2024 data
-- For manual execution, replace ${ds} with a fixed value like '202401'

-- ============================================================
-- ODS → DWD: Store Sales Data Cleaning Pipeline
-- Steps:
--   1. Join date dimension for calendar attributes
--   2. Join item dimension for product attributes
--   3. Filter invalid records (negative price, zero quantity, etc.)
--   4. Generate data quality flag (is_valid)
-- ============================================================

INSERT OVERWRITE TABLE dwd_store_sales PARTITION (ds='${ds}')
SELECT
    d.d_date                    AS sale_date,
    d.d_year                    AS sale_year,
    d.d_moy                     AS sale_month,
    d.d_qoy                     AS sale_quarter,
    d.d_weekend                 AS is_weekend,
    s.ss_item_sk                AS item_sk,
    i.i_item_id                 AS item_id,
    COALESCE(i.i_category, 'Unknown') AS item_category,
    COALESCE(i.i_class, 'Unknown')    AS item_class,
    COALESCE(i.i_brand, 'Unknown')    AS item_brand,
    i.i_current_price           AS item_current_price,
    s.ss_customer_sk            AS customer_sk,
    s.ss_store_sk               AS store_sk,
    s.ss_ticket_number          AS ticket_number,
    COALESCE(s.ss_quantity, 0)  AS quantity,
    s.ss_sales_price            AS sales_price,
    s.ss_ext_sales_price        AS ext_sales_price,
    s.ss_wholesale_cost         AS wholesale_cost,
    s.ss_net_profit             AS net_profit,
    COALESCE(s.ss_coupon_amt, 0) AS coupon_amt,

    -- Data quality indicator: valid / invalid record flag
    CASE
        WHEN s.ss_quantity IS NULL OR s.ss_quantity <= 0      THEN 'N'
        WHEN s.ss_sales_price IS NULL OR s.ss_sales_price < 0 THEN 'N'
        WHEN s.ss_ext_sales_price IS NULL                     THEN 'N'
        WHEN d.d_date IS NULL                                  THEN 'N'
        ELSE 'Y'
    END AS is_valid

FROM ods_store_sales_ext s

-- Join date dimension (filtered by partition month)
JOIN ods_date_dim_ext d
    ON s.ss_sold_date_sk = d.d_date_sk
    AND SUBSTR(REPLACE(d.d_date, '-', ''), 1, 6) = '${ds}'

-- Join item dimension (left join allows missing dimension data)
LEFT JOIN ods_item_ext i
    ON s.ss_item_sk = i.i_item_sk
;