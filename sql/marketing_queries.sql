-- Marketing Spend ROI & Budget Reallocation Analysis
-- MySQL 8.0+
-- Import the cleaned_marketing_data.csv into a table named marketing_campaigns.
-- Suggested import columns and types are included below.

CREATE DATABASE IF NOT EXISTS marketing_analytics;
USE marketing_analytics;

CREATE TABLE IF NOT EXISTS marketing_campaigns (
    Campaign_ID VARCHAR(20) PRIMARY KEY,
    Date DATE,
    Channel VARCHAR(100),
    Campaign_Name VARCHAR(150),
    Spend DECIMAL(12,2),
    Impressions BIGINT,
    Clicks BIGINT,
    Conversions BIGINT,
    Revenue DECIMAL(14,2),
    Customers BIGINT
);

-- 1. Preview records
SELECT * FROM marketing_campaigns LIMIT 10;

-- 2. Overall business performance
SELECT
    COUNT(*) AS total_campaigns,
    SUM(Spend) AS total_spend,
    SUM(Revenue) AS total_revenue,
    ROUND((SUM(Revenue) - SUM(Spend)) / NULLIF(SUM(Spend), 0) * 100, 2) AS overall_roi_pct,
    SUM(Conversions) AS total_conversions
FROM marketing_campaigns;

-- 3. Performance by marketing channel
SELECT
    Channel,
    COUNT(*) AS campaigns,
    SUM(Spend) AS total_spend,
    SUM(Revenue) AS total_revenue,
    ROUND((SUM(Revenue) - SUM(Spend)) / NULLIF(SUM(Spend), 0) * 100, 2) AS roi_pct,
    ROUND(SUM(Revenue) / NULLIF(SUM(Spend), 0), 2) AS roas,
    SUM(Clicks) AS clicks,
    SUM(Conversions) AS conversions
FROM marketing_campaigns
GROUP BY Channel
ORDER BY roi_pct DESC;

-- 4. Best 10 campaigns by ROI (exclude campaigns with no spend)
SELECT
    Campaign_ID, Campaign_Name, Channel, Spend, Revenue,
    ROUND((Revenue - Spend) / NULLIF(Spend, 0) * 100, 2) AS roi_pct
FROM marketing_campaigns
WHERE Spend > 0
ORDER BY roi_pct DESC
LIMIT 10;

-- 5. Monthly spend and revenue trend
SELECT
    DATE_FORMAT(Date, '%Y-%m') AS month,
    SUM(Spend) AS spend,
    SUM(Revenue) AS revenue,
    ROUND((SUM(Revenue) - SUM(Spend)) / NULLIF(SUM(Spend), 0) * 100, 2) AS roi_pct
FROM marketing_campaigns
GROUP BY DATE_FORMAT(Date, '%Y-%m')
ORDER BY month;

-- 6. Campaigns with high spend but low revenue
SELECT
    Campaign_ID, Campaign_Name, Channel, Spend, Revenue
FROM marketing_campaigns
WHERE Spend > (SELECT AVG(Spend) FROM marketing_campaigns)
  AND Revenue < (SELECT AVG(Revenue) FROM marketing_campaigns)
ORDER BY Spend DESC;

-- 7. CTR, CPC, CPA and conversion rate by channel
SELECT
    Channel,
    ROUND(SUM(Clicks) / NULLIF(SUM(Impressions), 0) * 100, 2) AS ctr_pct,
    ROUND(SUM(Spend) / NULLIF(SUM(Clicks), 0), 2) AS cpc,
    ROUND(SUM(Spend) / NULLIF(SUM(Conversions), 0), 2) AS cpa,
    ROUND(SUM(Conversions) / NULLIF(SUM(Clicks), 0) * 100, 2) AS conversion_rate_pct
FROM marketing_campaigns
GROUP BY Channel
ORDER BY ctr_pct DESC;

-- 8. Conditional performance labels
SELECT
    Channel,
    ROUND((SUM(Revenue) - SUM(Spend)) / NULLIF(SUM(Spend), 0) * 100, 2) AS roi_pct,
    CASE
        WHEN (SUM(Revenue) - SUM(Spend)) / NULLIF(SUM(Spend), 0) >= 2 THEN 'High ROI'
        WHEN (SUM(Revenue) - SUM(Spend)) / NULLIF(SUM(Spend), 0) >= 0 THEN 'Positive ROI'
        ELSE 'Negative ROI'
    END AS performance_category
FROM marketing_campaigns
GROUP BY Channel;

-- 9. Data quality checks
SELECT COUNT(*) AS duplicate_ids
FROM (
    SELECT Campaign_ID
    FROM marketing_campaigns
    GROUP BY Campaign_ID
    HAVING COUNT(*) > 1
) AS duplicates;

SELECT
    SUM(Spend IS NULL) AS missing_spend,
    SUM(Revenue IS NULL) AS missing_revenue,
    SUM(Channel IS NULL) AS missing_channel
FROM marketing_campaigns;
