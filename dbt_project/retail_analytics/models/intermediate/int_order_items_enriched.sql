SELECT
    -- Order item information
    oi.order_item_id,
    oi.order_id,
    oi.product_id,
    oi.quantity,
    oi.unit_price,
    oi.discount_pct,

    -- Order information
    o.customer_id,
    o.order_date,
    o.status AS order_status,

    -- Product information
    p.product_name,
    p.sku,
    p.category_id,

    -- Category information
    c.category_name,

    -- Sales calculations
    oi.quantity * oi.unit_price AS gross_amount,

    oi.quantity * oi.unit_price
        * (oi.discount_pct / 100.0) AS discount_amount,

    oi.quantity * oi.unit_price
        * (1 - oi.discount_pct / 100.0) AS net_sales_amount,

    -- Timestamps
    oi.created_at,
    oi.updated_at

FROM {{ ref('stg_order_items') }} AS oi

LEFT JOIN {{ ref('stg_orders') }} AS o
    ON oi.order_id = o.order_id

LEFT JOIN {{ ref('stg_products') }} AS p
    ON oi.product_id = p.product_id

LEFT JOIN {{ ref('stg_categories') }} AS c
    ON p.category_id = c.category_id