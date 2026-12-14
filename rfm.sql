-- RFM features from raw transaction logs, with window functions (NTILE) for scoring.
WITH snapshot AS (SELECT DATE(MAX(invoice_date), '+1 day') AS snap FROM transactions),
rfm AS (
  SELECT t.customer_id,
         CAST(julianday((SELECT snap FROM snapshot)) - julianday(MAX(t.invoice_date)) AS INT) AS recency,
         COUNT(DISTINCT t.invoice_id) AS frequency,
         ROUND(SUM(t.amount), 2)      AS monetary
  FROM transactions t GROUP BY t.customer_id
)
SELECT customer_id, recency, frequency, monetary,
       NTILE(5) OVER (ORDER BY recency DESC)  AS r_score,
       NTILE(5) OVER (ORDER BY frequency)     AS f_score,
       NTILE(5) OVER (ORDER BY monetary)      AS m_score
FROM rfm;
