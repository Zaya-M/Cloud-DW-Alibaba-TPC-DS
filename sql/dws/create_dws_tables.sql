-- ============================================================
-- DWS Layer: Aggregated Analytics Tables
-- ============================================================
-- File: sql/dws/create_dws_tables.sql


-- ============================================================
-- Table: Monthly Category Sales Aggregation
-- Description: Aggregated sales metrics by month and product category
-- ============================================================
CREATE TABLE IF NOT EXISTS dws_monthly_category_sales
(
    sale_year           INT,
    sale_month          INT,
    sale_yearmonth      STRING      COMMENT 'Year-Month (YYYYMM)',
    item_category       STRING      COMMENT 'Product category (high-level)',
    item_class          STRING      COMMENT 'Product sub-category',
    total_quantity      BIGINT      COMMENT 'Total sold quantity',
    total_sales_amt     DECIMAL(15,2) COMMENT 'Total sales amount',
    total_cost_amt      DECIMAL(15,2) COMMENT 'Total cost amount',
    total_profit        DECIMAL(15,2) COMMENT 'Total profit',
    total_coupon_amt    DECIMAL(15,2) COMMENT 'Total coupon discount amount',
    order_count         BIGINT      COMMENT 'Number of orders',
    avg_sales_price     DECIMAL(7,2) COMMENT 'Average selling price',
    profit_margin_pct   DECIMAL(5,2) COMMENT 'Profit margin (%)'
)
PARTITIONED BY (ds STRING)
STORED AS ORC
COMMENT 'DWS layer - monthly category sales aggregation';


-- ============================================================
-- Table: Brand Ranking
-- Description: Brand-level sales ranking across full period
-- ============================================================
CREATE TABLE IF NOT EXISTS dws_brand_ranking
(
    item_brand          STRING,
    item_category       STRING,
    total_sales_amt     DECIMAL(15,2),
    total_quantity      BIGINT,
    total_profit        DECIMAL(15,2),
    avg_unit_price      DECIMAL(7,2),
    sale_days           INT         COMMENT 'Number of active sales days',
    brand_rank          BIGINT      COMMENT 'Ranking based on total sales amount'
)
PARTITIONED BY (ds STRING)
STORED AS ORC
COMMENT 'DWS layer - brand sales ranking';