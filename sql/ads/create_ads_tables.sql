-- ============================================================
-- ADS Layer: Application Data Service Layer
-- Used for BI dashboards and KPI queries
-- ============================================================
-- File: sql/ads/create_ads_tables.sql


-- ============================================================
-- ADS: Core KPI Summary Table
-- ============================================================
CREATE TABLE IF NOT EXISTS ads_kpi_summary
(
    metric_name         STRING      COMMENT 'Metric name',
    metric_value        DOUBLE      COMMENT 'Metric value',
    metric_unit         STRING      COMMENT 'Unit of measure',
    metric_desc         STRING      COMMENT 'Metric description',
    stat_period         STRING      COMMENT 'Statistical period'
)
PARTITIONED BY (ds STRING)
STORED AS ORC
COMMENT 'ADS layer - core KPI summary table';


-- ============================================================
-- ADS: Monthly Sales Trend (for line chart visualization)
-- ============================================================
CREATE TABLE IF NOT EXISTS ads_monthly_sales_trend
(
    sale_yearmonth      STRING,
    total_sales_amt     DECIMAL(15,2),
    total_orders        BIGINT,
    total_profit        DECIMAL(15,2),
    profit_margin_pct   DECIMAL(5,2),
    mom_growth_pct      DECIMAL(5,2)    COMMENT 'Month-over-month growth rate (%)'
)
PARTITIONED BY (ds STRING)
STORED AS ORC
COMMENT 'ADS layer - monthly sales trend analysis';


-- ============================================================
-- ADS: Top 10 Categories Ranking (bar chart data)
-- ============================================================
CREATE TABLE IF NOT EXISTS ads_top10_categories
(
    rank_no             INT,
    item_category       STRING,
    total_sales_amt     DECIMAL(15,2),
    total_quantity      BIGINT,
    profit_margin_pct   DECIMAL(5,2),
    sales_pct           DECIMAL(5,2)    COMMENT 'Percentage of total sales'
)
PARTITIONED BY (ds STRING)
STORED AS ORC
COMMENT 'ADS layer - top 10 category ranking';