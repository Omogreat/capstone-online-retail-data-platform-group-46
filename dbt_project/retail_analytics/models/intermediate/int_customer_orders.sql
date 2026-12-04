WITH customer_order_summary AS (

    SELECT
        customer_id,

        COUNT(DISTINCT order_id) AS total_orders,

        COUNT(DISTINCT order_id) FILTER (
            WHERE status IN ('completed', 'complete')
        ) AS completed_orders,

        SUM(
            CASE
                WHEN status IN ('completed', 'complete')
                THEN total_amount
                ELSE 0
            END
        ) AS total_completed_spending,

        MIN(order_date) AS first_order_date,

        MAX(order_date) AS most_recent_order_date

    FROM {{ ref('stg_orders') }}

    GROUP BY customer_id

)

SELECT
    c.customer_id,
    c.first_name,
    c.last_name,
    c.email,
    c.signup_date,
    c.is_active,

    COALESCE(s.total_orders, 0) AS total_orders,

    COALESCE(s.completed_orders, 0) AS completed_orders,

    COALESCE(s.total_completed_spending, 0) AS total_completed_spending,

    s.first_order_date,

    s.most_recent_order_date

FROM {{ ref('stg_customers') }} AS c

LEFT JOIN customer_order_summary AS s
    ON c.customer_id = s.customer_id