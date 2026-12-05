-- QUERY 1: MONTHLY REVENUE GROWTH
-- Question: What is the monthly revenue, 
-- and how does it compare with the previous month? (CTE + LAG)?
-- Interpretation: October recorded the highest monthly revenue (₦7,491,610), 
-- while February recorded the highest growth (697.57%).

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




-- QUERY 2: TOP 5 PRODUCTS PER CATEGORY
-- Question: What are the top 5 products by revenue 
-- within each category? (window function ranking)
-- Interpretation: Smart Watch was the highest-revenue product overall, 
-- generating approximately ₦3.29 million.

WITH product_revenue AS (

    SELECT
        dc.category_name,
        dp.product_id,
        dp.product_name,

        SUM(f.quantity) AS units_sold,

        SUM(f.gross_amount) AS gross_revenue,

        SUM(f.discount_amount) AS total_discount,

        SUM(f.net_sales_amount) AS net_revenue

    FROM analytics.fact_sales AS f

    INNER JOIN analytics.dim_products AS dp
        ON f.product_key = dp.product_key

    INNER JOIN analytics.dim_categories AS dc
        ON f.category_key = dc.category_key

    WHERE f.order_status IN ('completed', 'complete')

    GROUP BY
        dc.category_name,
        dp.product_id,
        dp.product_name
),

ranked_products AS (

    SELECT
        *,

        DENSE_RANK() OVER (
            PARTITION BY category_name
            ORDER BY net_revenue DESC
        ) AS product_rank

    FROM product_revenue
)

SELECT
    category_name,
    product_id,
    product_name,
    units_sold,
    gross_revenue,
    total_discount,
    net_revenue,
    product_rank

FROM ranked_products

WHERE product_rank <= 5

ORDER BY
    category_name,
    product_rank;




-- QUERY 3: CUSTOMER LIFETIME VALUE
-- Question: What is each customer's lifetime value, 
-- and which tier (Gold, Silver, Bronze) are they in? (CASE or NTILE)
-- Interpretation: Halima Salami had the highest lifetime value at ₦622,750. 
-- Only two customers qualified for the Gold tier.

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
                THEN 'Gold'

            WHEN cm.lifetime_value >= 200000
                THEN 'Silver'

            ELSE 'Bronze'
        END AS customer_tier

    FROM analytics.dim_customers AS dc

    LEFT JOIN customer_metrics AS cm
        ON dc.customer_key = cm.customer_key
)

SELECT
    customer_id,
    full_name,
    total_completed_orders,
    lifetime_value,
    ROUND(average_order_value, 2) AS average_order_value,
    customer_tier

FROM customer_segments

ORDER BY lifetime_value DESC;




-- QUERY 4: PAYMENT SUCCESS RATE
-- Question: What is the payment success rate by payment method?
-- Interpretation: Pay on delivery had the highest success rate at 79.55%, 
-- while bank transfer generated the highest successful payment amount of ₦13,860,660.

WITH payment_metrics AS (
    SELECT
        payment_method,

        COUNT(*) AS total_payments,

        COUNT(*) FILTER (
            WHERE payment_status = 'successful'
        ) AS successful_payments,

        COUNT(*) FILTER (
            WHERE payment_status = 'failed'
        ) AS failed_payments,

        COUNT(*) FILTER (
            WHERE payment_status = 'pending'
        ) AS pending_payments,

        COUNT(*) FILTER (
            WHERE payment_status = 'refunded'
        ) AS refunded_payments,

        SUM(amount) AS total_payment_amount,

        SUM(amount) FILTER (
            WHERE payment_status = 'successful'
        ) AS successful_payment_amount

    FROM analytics.fact_payments
    GROUP BY payment_method
)

SELECT
    payment_method,
    total_payments,
    successful_payments,
    failed_payments,
    pending_payments,
    refunded_payments,

    ROUND(
        successful_payments * 100.0
        / NULLIF(total_payments, 0),
        2
    ) AS success_rate_percentage,

    total_payment_amount,
    successful_payment_amount

FROM payment_metrics
ORDER BY success_rate_percentage DESC;




-- QUERY 5: NEW VS RETURNING CUSTOMERS
-- Question: How many customers are new versus returning each month?
-- Interpretation: October recorded 91 purchasing customers, 
-- including 72 returning customers. 
-- June was the first month returning customers outnumbered new customers.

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