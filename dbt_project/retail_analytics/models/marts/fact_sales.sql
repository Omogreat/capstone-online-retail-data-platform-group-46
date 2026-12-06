{{
    config(
        materialized='incremental',
        unique_key='order_item_id',
        incremental_strategy='delete+insert'
    )
}}

SELECT
    MD5(oi.order_item_id::TEXT) AS sales_key,

    oi.order_item_id,
    oi.order_id,

    dc.customer_key,
    dp.product_key,
    dcat.category_key,
    dd.date_key,

    oi.quantity,
    oi.unit_price,
    oi.discount_pct,

    oi.gross_amount,
    oi.discount_amount,
    oi.net_sales_amount,

    oi.order_status,
    oi.updated_at

FROM {{ ref('int_order_items_enriched') }} AS oi

LEFT JOIN {{ ref('dim_customers') }} AS dc
    ON oi.customer_id = dc.customer_id

LEFT JOIN {{ ref('dim_products') }} AS dp
    ON oi.product_id = dp.product_id

LEFT JOIN {{ ref('dim_categories') }} AS dcat
    ON oi.category_id = dcat.category_id

LEFT JOIN {{ ref('dim_dates') }} AS dd
    ON oi.order_date::DATE = dd.date_day

WHERE oi.updated_at <= CURRENT_TIMESTAMP

{% if is_incremental() %}

AND oi.updated_at >= (

    SELECT COALESCE(
        MAX(existing_fact.updated_at),
        '1900-01-01'::TIMESTAMPTZ
    )

    FROM {{ this }} AS existing_fact

    WHERE existing_fact.updated_at <= CURRENT_TIMESTAMP

)

{% endif %}