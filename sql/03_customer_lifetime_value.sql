WITH customer_order_totals AS (

    SELECT
        customer_key,
        order_id,
        SUM(net_sales_amount) AS order_value

    FROM analytics.fact_sales

    WHERE order_status IN ('completed', 'complete')

    GROUP BY
        customer_key,
        order_id
),

customer_metrics AS (

    SELECT
        customer_key,

        COUNT(order_id) AS total_completed_orders,

        SUM(order_value) AS lifetime_value,

        AVG(order_value) AS average_order_value

    FROM customer_order_totals

    GROUP BY customer_key
),

customer_segments AS (

    SELECT
        dc.customer_id,
        dc.full_name,
        dc.email,
        dc.signup_date,

        COALESCE(cm.total_completed_orders, 0)
            AS total_completed_orders,

        COALESCE(cm.lifetime_value, 0)
            AS lifetime_value,

        COALESCE(cm.average_order_value, 0)
            AS average_order_value,

        CASE
            WHEN COALESCE(cm.total_completed_orders, 0) = 0
                THEN 'No Completed Orders'

            WHEN cm.lifetime_value >= 500000
                THEN 'High Value'

            WHEN cm.lifetime_value >= 200000
                THEN 'Medium Value'

            ELSE 'Low Value'
        END AS customer_segment

    FROM analytics.dim_customers AS dc

    LEFT JOIN customer_metrics AS cm
        ON dc.customer_key = cm.customer_key
)

SELECT
    customer_id,
    full_name,
    email,
    signup_date,
    total_completed_orders,
    lifetime_value,
    ROUND(average_order_value, 2) AS average_order_value,
    customer_segment

FROM customer_segments

ORDER BY lifetime_value DESC;