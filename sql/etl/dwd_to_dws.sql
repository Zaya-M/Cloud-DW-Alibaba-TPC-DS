-- ============================================================
-- File: sql/etl/dwd_to_dws.sql
-- Purpose: Aggregate data from DWD layer to DWS layer
-- ============================================================

-- ============================================================
-- DWD → DWS: Monthly category sales aggregation
-- ============================================================
INSERT OVERWRITE TABLE dws_monthly_category_sales PARTITION (ds='${ds}')
SELECT
    sale_year,
    sale_month,
    CONCAT(CAST(sale_year AS STRING), LPAD(CAST(sale_month AS STRING), 2, '0')) AS sale_yearmonth,
    item_category,
    item_class,
    SUM(quantity)                           AS total_quantity,
    ROUND(SUM(ext_sales_price), 2)          AS total_sales_amt,
    ROUND(SUM(wholesale_cost * quantity), 2) AS total_cost_amt,
    ROUND(SUM(net_profit), 2)               AS total_profit,
    ROUND(SUM(coupon_amt), 2)               AS total_coupon_amt,
    COUNT(DISTINCT ticket_number)           AS order_count,
    ROUND(AVG(sales_price), 2)              AS avg_sales_price,
    ROUND(
        SUM(net_profit) / NULLIF(SUM(ext_sales_price), 0) * 100
    , 2)                                    AS profit_margin_pct
FROM dwd_store_sales
WHERE ds = '${ds}'
  AND is_valid = 'Y'
  AND item_category IS NOT NULL
GROUP BY
    sale_year,
    sale_month,
    item_category,
    item_class
;

-- ============================================================
-- DWD → DWS: Brand sales ranking (full refresh)
-- Note: This query aggregates all partitions of DWD data
-- ============================================================
INSERT OVERWRITE TABLE dws_brand_ranking PARTITION (ds='${ds}')
SELECT
    item_brand,
    item_category,
    ROUND(SUM(ext_sales_price), 2)      AS total_sales_amt,
    SUM(quantity)                       AS total_quantity,
    ROUND(SUM(net_profit), 2)           AS total_profit,
    ROUND(AVG(sales_price), 2)          AS avg_unit_price,
    COUNT(DISTINCT sale_date)           AS sale_days,
    ROW_NUMBER() OVER (
        ORDER BY SUM(ext_sales_price) DESC
    )                                   AS brand_rank
FROM dwd_store_sales
WHERE is_valid = 'Y'
  AND item_brand != 'Unknown'
GROUP BY item_brand, item_category
;