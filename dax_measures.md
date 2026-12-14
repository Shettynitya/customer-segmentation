# Power BI DAX measures (load outputs/rfm_segments.csv)
```DAX
Customers = DISTINCTCOUNT(rfm_segments[customer_id])
Total Revenue = SUM(rfm_segments[monetary])
Revenue Share % = DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALL(rfm_segments[segment])))
Avg Recency = AVERAGE(rfm_segments[recency])
Avg Frequency = AVERAGE(rfm_segments[frequency])
```
Visuals: segment distribution (donut), revenue concentration by segment (bar), RFM scatter.
