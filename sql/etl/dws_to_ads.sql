-- ============================================================
-- File: sql/etl/dws_to_ads.sql
-- Layer: DWS → ADS (Application Layer)
-- Purpose: Compute final business metrics and analytical KPIs
-- ============================================================


-- ============================================================
-- ADS: Monthly Sales Trend (with MoM growth)
-- ============================================================
INSERT OVERWRITE TABLE ads_monthly_sales_trend PARTITION (ds='${ds}')
SELECT
    sale_yearmonth,
    ROUND(SUM(total_sales_amt), 2)          AS total_sales_amt,
    SUM(order_count)                        AS total_orders,
    ROUND(SUM(total_profit), 2)             AS total_profit,
    ROUND(
        SUM(total_profit) / NULLIF(SUM(total_sales_amt), 0) * 100
    , 2)                                    AS profit_margin_pct,

    -- Month-over-Month growth rate
    -- LAG function retrieves previous month value
    ROUND(
        (SUM(total_sales_amt) - LAG(SUM(total_sales_amt), 1) OVER (ORDER BY sale_yearmonth)) /
        NULLIF(LAG(SUM(total_sales_amt), 1) OVER (ORDER BY sale_yearmonth), 0) * 100
    , 2)                                    AS mom_growth_pct
FROM dws_monthly_category_sales
WHERE ds = '${ds}'
GROUP BY sale_yearmonth
ORDER BY sale_yearmonth
;


-- ============================================================
-- ADS: Top 10 Product Categories Ranking
-- ============================================================
INSERT OVERWRITE TABLE ads_top10_categories PARTITION (ds='${ds}')
SELECT
    ROW_NUMBER() OVER (ORDER BY SUM(total_sales_amt) DESC) AS rank_no,
    item_category,
    ROUND(SUM(total_sales_amt), 2)          AS total_sales_amt,
    SUM(total_quantity)                     AS total_quantity,
    ROUND(
        SUM(total_profit) / NULLIF(SUM(total_sales_amt), 0) * 100
    , 2)                                    AS profit_margin_pct,

    -- Contribution of each category to total revenue
    ROUND(
        SUM(total_sales_amt) /
        SUM(SUM(total_sales_amt)) OVER () * 100
    , 2)                                    AS sales_pct
FROM dws_monthly_category_sales
WHERE ds = '${ds}'
  AND item_category != 'Unknown'
GROUP BY item_category
ORDER BY total_sales_amt DESC
LIMIT 10
;


-- ============================================================
-- ADS: KPI Summary Table
-- ============================================================
-- Business KPIs computed from DWS aggregated layer:
-- 1. Total GMV
-- 2. Total Orders
-- 3. Average Order Value (AOV)
-- 4. Overall Profit Margin
-- 5. Top Category (by revenue)
-- 6. Coupon Usage Rate (planned metric)
-- ============================================================

INSERT OVERWRITE TABLE ads_kpi_summary PARTITION (ds='${ds}')
SELECT metric_name, metric_value, metric_unit, metric_desc, stat_period
FROM (

    -- Total GMV
    SELECT
        'Total GMV' AS metric_name,
        SUM(total_sales_amt) AS metric_value,
        'USD' AS metric_unit,
        'Total revenue from TPC-DS retail sales' AS metric_desc,
        'All Time' AS stat_period
    FROM dws_monthly_category_sales
    WHERE ds = '${ds}'

    UNION ALL

    -- Total Orders
    SELECT
        'Total Orders',
        SUM(order_count),
        'orders',
        'Total number of retail orders',
        'All Time'
    FROM dws_monthly_category_sales
    WHERE ds = '${ds}'

    UNION ALL

    -- Average Order Value (AOV)
    SELECT
        'Average Order Value',
        ROUND(SUM(total_sales_amt) / NULLIF(SUM(order_count), 0), 2),
        'USD',
        'GMV divided by total orders',
        'All Time'
    FROM dws_monthly_category_sales
    WHERE ds = '${ds}'

    UNION ALL

    -- Overall Profit Margin
    SELECT
        'Overall Profit Margin',
        ROUND(SUM(total_profit) / NULLIF(SUM(total_sales_amt), 0) * 100, 2),
        '%',
        'Total profit / total revenue × 100',
        'All Time'
    FROM dws_monthly_category_sales
    WHERE ds = '${ds}'
) t
;