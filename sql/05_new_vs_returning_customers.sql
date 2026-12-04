WITH customer_monthly_orders AS (
    SELECT
        f.customer_key,
        DATE_TRUNC('month', dd.date_day)::DATE AS purchase_month,
        COUNT(DISTINCT f.order_id) AS total_orders,
        SUM(f.net_sales_amount) AS monthly_revenue
    FROM analytics.fact_sales AS f
    INNER JOIN analytics.dim_dates AS dd
        ON f.date_key = dd.date_key
    WHERE f.order_status IN ('completed', 'complete')
    GROUP BY
        f.customer_key,
        DATE_TRUNC('month', dd.date_day)::DATE
),

customer_first_purchase AS (
    SELECT
        customer_key,
        MIN(purchase_month) AS first_purchase_month
    FROM customer_monthly_orders
    GROUP BY customer_key
),

customer_classification AS (
    SELECT
        cmo.customer_key,
        cmo.purchase_month,
        cmo.total_orders,
        cmo.monthly_revenue,
        cfp.first_purchase_month,

        CASE
            WHEN cmo.purchase_month = cfp.first_purchase_month
                THEN 'New Customer'
            ELSE 'Returning Customer'
        END AS customer_type

    FROM customer_monthly_orders AS cmo
    INNER JOIN customer_first_purchase AS cfp
        ON cmo.customer_key = cfp.customer_key
)

SELECT
    purchase_month,

    COUNT(DISTINCT customer_key) AS total_customers,

    COUNT(DISTINCT customer_key) FILTER (
        WHERE customer_type = 'New Customer'
    ) AS new_customers,

    COUNT(DISTINCT customer_key) FILTER (
        WHERE customer_type = 'Returning Customer'
    ) AS returning_customers,

    SUM(total_orders) AS total_completed_orders,

    SUM(monthly_revenue) AS monthly_revenue

FROM customer_classification
GROUP BY purchase_month
ORDER BY purchase_month;