WITH product_revenue AS (

    SELECT
        dc.category_name,
        dp.product_id,
        dp.product_name,
        dp.sku,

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
        dp.product_name,
        dp.sku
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
    sku,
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