WITH monthly_revenue AS (

    SELECT
        DATE_TRUNC('month', dd.date_day)::DATE AS month_start_date,
        SUM(f.net_sales_amount) AS monthly_revenue

    FROM analytics.fact_sales AS f

    INNER JOIN analytics.dim_dates AS dd
        ON f.date_key = dd.date_key

    WHERE f.order_status IN ('completed', 'complete')

    GROUP BY 1
),

revenue_with_previous_month AS (

    SELECT
        month_start_date,
        monthly_revenue,

        LAG(monthly_revenue) OVER (
            ORDER BY month_start_date
        ) AS previous_month_revenue

    FROM monthly_revenue
)

SELECT
    month_start_date,
    monthly_revenue,
    previous_month_revenue,

    monthly_revenue - previous_month_revenue
        AS revenue_change,

    ROUND(
        (
            monthly_revenue - previous_month_revenue
        ) / NULLIF(previous_month_revenue, 0) * 100,
        2
    ) AS growth_percentage

FROM revenue_with_previous_month

ORDER BY month_start_date;