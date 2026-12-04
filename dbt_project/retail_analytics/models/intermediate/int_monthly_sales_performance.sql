WITH monthly_sales AS (

    SELECT
        DATE_TRUNC('month', dd.date_day)::DATE AS month_start_date,

        SUM(f.net_sales_amount) AS actual_revenue,

        COUNT(DISTINCT f.order_id) AS total_orders

    FROM {{ ref('fact_sales') }} AS f

    INNER JOIN {{ ref('dim_dates') }} AS dd
        ON f.date_key = dd.date_key

    WHERE f.order_status IN ('completed', 'complete')

    GROUP BY 1

)

SELECT
    t.month_start_date,

    COALESCE(s.actual_revenue, 0) AS actual_revenue,

    t.revenue_target,

    COALESCE(s.actual_revenue, 0)
        - t.revenue_target AS revenue_difference,

    ROUND(
        COALESCE(s.actual_revenue, 0)
        / NULLIF(t.revenue_target, 0) * 100,
        2
    ) AS target_achievement_percentage,

    COALESCE(s.total_orders, 0) AS total_orders,

    CASE
        WHEN COALESCE(s.actual_revenue, 0) >= t.revenue_target
        THEN 'Target Achieved'
        ELSE 'Target Not Achieved'
    END AS target_status

FROM {{ ref('monthly_sales_targets') }} AS t

LEFT JOIN monthly_sales AS s
    ON t.month_start_date = s.month_start_date